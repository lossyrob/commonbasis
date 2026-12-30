"""One restricted specialist query over a host-pinned private projection.

Only run() crosses the host boundary. The host owns the path, table catalog,
authorization, and exclusion of concurrent writers for the whole call.
"""

from contextlib import closing
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys


MAX_SQL = 32_768
MAX_REQUEST = 1_000_000
MAX_RESULT = 2_000_000
MAX_ROWS = 2_000
MAX_STEPS = 2_000_000
HEAP = 64 * 1024 * 1024
TIMEOUT = 5
FUNCTIONS = frozenset("""
    abs avg coalesce count dense_rank glob group_concat ifnull instr
    json_array_length json_extract json_type json_valid length like lower
    ltrim max min nullif rank round row_number rtrim substr sum total trim
    typeof upper
""".split())
NAME = re.compile(r"[a-z][a-z0-9_]{0,62}")
# A small lexical subset. Reassemble accepted tokens, never interpolate a
# binding or execute the original text after screening a different spelling.
TOKEN = re.compile(r"""
    \s+ | --[^\n]* | /\*.*?\*/ | '(?:''|[^'])*'
    | "[a-zA-Z_][a-zA-Z_0-9]*" | :?[a-zA-Z_][a-zA-Z_0-9]*
    | (?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?
    | <> | != | <= | >= | == | \|\| | [-+*/%(),.;=<>]
""", re.VERBOSE | re.DOTALL)


class _Refusal(ValueError):
    """A fixed diagnostic safe to return to the investigator."""


def _check(ok, reason):
    if not ok:
        raise _Refusal(reason)


def _encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def _statement(sql, params, names, reserved, ctes):
    _check(isinstance(sql, str) and "\0" not in sql and len(sql.encode()) <= MAX_SQL,
           "invalid or oversized SQL")
    tokens, parts = [], []
    offset = 0
    while offset < len(sql):
        match = TOKEN.match(sql, offset)
        _check(match is not None, "unsupported SQL token")
        token = match[0]
        offset = match.end()
        _check(token != "/" or not sql.startswith("/*", match.start()), "unclosed comment")
        if token.isspace() or token.startswith(("--", "/*")):
            parts.append(" ")
            continue
        # Avoid SQLite's fallback from misspelled quoted columns to strings.
        tokens.append("[" + token[1:-1] + "]" if token.startswith('"') else token)
        parts.append(tokens[-1])
    if tokens and tokens[-1] == ";":
        tokens.pop()
    words = [s.lower() for s in tokens]
    _check(words and words[0] in ("select", "with") and ";" not in words,
           "expected one SELECT or WITH query")
    _check({s[1:] for s in tokens if s.startswith(":")} == params.keys(),
           "use exactly the named :parameters in the query")

    # Keep a CTE from silently replacing a host relation or an imported view,
    # even in a nested or unused WITH. Skip balanced groups in each header.
    stack, end = [], {}
    for i, word in enumerate(words):
        if word == "(":
            stack.append(i)
            _check(len(stack) <= 48, "SQL nesting limit")
        elif word == ")":
            _check(stack, "unbalanced parentheses")
            end[stack.pop()] = i + 1
        elif (word.strip("[]") == "blob"
              or (word == "x" and i + 1 < len(words) and words[i + 1].startswith("'"))):
            raise _Refusal("binary SQL values are unsupported")
        elif word.strip("[]").startswith(("sqlite_", "pragma_")):
            raise _Refusal("reserved SQL name")
    _check(not stack, "unbalanced parentheses")
    words.extend([""] * 4)
    local, headers = set(), set()
    for i, word in enumerate(words):
        if word != "with":
            continue
        j = i + 1 + (words[i + 1] == "recursive")
        while True:
            name = words[j].strip("[]")
            _check(NAME.fullmatch(name) and name not in reserved,
                   "invalid or shadowing WITH name")
            local.add(name)
            headers.add(j)
            j = end.get(j + 1, j + 1)
            _check(words[j] == "as", "expected AS in WITH")
            j += 1
            if words[j] == "not":
                j += 1
            if words[j] == "materialized":
                j += 1
            _check(j in end, "expected WITH body")
            j = end[j]
            if words[j] != ",":
                break
            j += 1
        _check(words[j] == "select", "WITH must end in SELECT")

    # Exclude table-valued functions and undeclared sources before SQLite
    # prepares a virtual table. Authorize the resolved reads independently.
    ctes.update(local)
    sources = names | local
    syntax = set("""all and as between by case cast distinct else escape exists filter
                    from having in is join limit materialized not offset on or over select
                    then using values when where""".split())
    in_from = [False]
    for i, word in enumerate(words):
        if (word and words[i + 1] == "(" and i not in headers
                and (word[0].isalpha() or word[0] in "_[")):
            _check(word in syntax or word.strip("[]") in FUNCTIONS, "unsupported SQL function")
        if word == "(":
            in_from.append(False)
        elif word == ")":
            in_from.pop()
        elif word in ("where", "order", "group", "having", "window", "limit",
                      "union", "intersect", "except"):
            in_from[-1] = False
        elif word == "in":
            _check(words[i + 1] == "(", "use IN with a list or subquery")
        elif word in ("from", "join") or (word == "," and in_from[-1]):
            in_from[-1] = True
            j = i + 1
            if words[j] == "(":
                _check(words[j + 1] in ("select", "with"), "expected subquery")
                continue
            if words[j + 1] == ".":
                _check(words[j].strip("[]") in ("temp", "main"), "unknown schema")
                j += 2
            _check(words[j].strip("[]") in sources and words[j + 1] != "(",
                   "unknown or unsupported relation")
    return "".join(parts).strip()


def _memory_guard(db):
    # SQLite's hard heap ceiling is process-global. Set it only in the child
    # and read it back. Some Apple builds silently leave it at zero.
    db.execute(f"PRAGMA hard_heap_limit={HEAP}")
    limit = db.execute("PRAGMA hard_heap_limit").fetchone()
    if limit and 0 < limit[0] <= HEAP:
        return lambda: False
    if sys.platform == "darwin":
        import resource
        # Darwin reports peak resident bytes. Check every VM callback and
        # again before returning. This is a tripwire, not an allocator cap.
        def exceeded():
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return not (0 < peak < 96 * 1024 * 1024)
        return exceeded
    raise ValueError("SQLite heap limit unavailable")


def _query(db, tables, sql, params, definitions):
    over_memory = lambda: False
    steps = 0

    def progress():
        nonlocal steps
        steps += 1
        return steps > MAX_STEPS or over_memory()

    db.set_progress_handler(progress, 1)
    over_memory = _memory_guard(db)
    db.execute("PRAGMA temp_store=MEMORY")
    db.execute("PRAGMA trusted_schema=OFF")
    _check(any(row[0] in ("TEMP_STORE=1", "TEMP_STORE=2", "TEMP_STORE=3")
               for row in db.execute("PRAGMA compile_options"))
           and db.execute("PRAGMA temp_store").fetchone() == (2,)
           and db.execute("PRAGMA trusted_schema").fetchone() == (0,),
           "required SQLite protections unavailable")
    if hasattr(db, "setlimit"):
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 4 * MAX_RESULT)
        db.setlimit(sqlite3.SQLITE_LIMIT_VDBE_OP, 100_000)
    schema = dict(db.execute("SELECT lower(name), sql FROM main.sqlite_master"))
    modules = {row[0].lower() for row in db.execute("PRAGMA module_list")}
    reserved = schema.keys() | modules | {"main", "temp"}
    _check(all((schema.get(name) or "").upper().startswith("CREATE TABLE ") for name in tables)
           and not definitions.keys() & reserved, "invalid projection catalog or shadowing view")
    names = set(tables) | definitions.keys()
    ctes = set()
    reserved.update(names)
    sql = _statement(sql, params, names, reserved, ctes)
    for name, body in sorted(definitions.items()):
        # The prefix, simple validated name and single SELECT are the only
        # permitted setup DDL. The attached projection is always read-only.
        select = _statement(body, {}, names, reserved, ctes)
        db.execute(f'CREATE TEMP VIEW "{name}" AS {select}')
    db.execute("PRAGMA query_only=ON")
    _check(db.execute("PRAGMA query_only").fetchone() == (1,), "read-only guard unavailable")

    def authorize(op, obj, detail, database, origin):
        if op in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE):
            return sqlite3.SQLITE_OK
        if op == sqlite3.SQLITE_FUNCTION and detail in FUNCTIONS:
            return sqlite3.SQLITE_OK
        # COUNT(*) over a recursive relation can read a synthetic name.
        # Only admit that empty-column callback for a declared CTE which
        # cannot collide with an object in the catalog or module registry.
        if (op == sqlite3.SQLITE_READ and database is None and detail == ""
                and obj and obj.lower() in ctes):
            return sqlite3.SQLITE_OK
        if op == sqlite3.SQLITE_READ and obj in names:
            expected = "temp" if obj in definitions else "main"
            # COUNT(*) can issue an empty-column read with no schema.
            if database == expected or (database is None and detail == ""):
                return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    db.set_authorizer(authorize)
    for name in sorted(definitions):
        db.execute(f'SELECT * FROM temp."{name}" LIMIT 0')
    # Stop repeated wide text columns during row conversion, before Python
    # builds the entire row. The encoded byte check below includes escaping.
    text_bytes = 0

    def text(raw):
        nonlocal text_bytes
        text_bytes += len(raw)
        _check(text_bytes <= MAX_RESULT, "result limit, narrow the query")
        return raw.decode("utf-8")

    db.text_factory = text
    cursor = db.execute(sql, params)
    _check(cursor.description, "no result columns")
    columns = [c[0] for c in cursor.description]
    rows = []
    size = len(_encode(columns))
    for row in cursor:
        size += len(_encode(row)) + 1
        _check(len(rows) < MAX_ROWS and size <= MAX_RESULT, "result limit, narrow the query")
        rows.append(row)
    output = _encode(dict(columns=columns, rows=rows, steps=steps))
    _check(0 < steps <= MAX_STEPS and len(output) <= MAX_RESULT and not over_memory(),
           "query resource limit")
    return output


def _main():
    try:
        path, tables, sql, params, definitions = json.loads(sys.stdin.buffer.read(MAX_REQUEST + 1))
        uri = Path(path).as_uri() + "?mode=ro&immutable=1"
        with closing(sqlite3.connect(uri, uri=True, cached_statements=0)) as db:
            output = _query(db, tables, sql, params, definitions)
    except _Refusal as exc:
        output = _encode({"error": str(exc)})
    except (ValueError, sqlite3.Error, sqlite3.Warning, TypeError, MemoryError, OverflowError):
        # Diagnostics from SQLite can include private contents or host paths.
        sys.exit(1)
    sys.stdout.buffer.write(output)


def run(path, tables, sql, params, definitions):
    """Return a complete JSON result with VM progress count or raise ValueError."""
    _check(isinstance(path, Path) and isinstance(tables, list)
           and isinstance(params, dict) and isinstance(definitions, dict)
           and len(definitions) <= 16 and len(params) <= 128, "invalid query arguments")
    names = tables + list(definitions)
    _check(all(isinstance(n, str) and NAME.fullmatch(n)
               and not n.startswith(("sqlite_", "pragma_")) for n in names)
           and len(names) == len(set(names)), "invalid or shadowing name")
    for key, value in params.items():
        _check(isinstance(key, str) and (value is None or type(value) in (bool, str)
               or (type(value) is int and -(2**63) <= value < 2**63)
               or (type(value) is float and math.isfinite(value))), "invalid SQL binding")
    _check(isinstance(sql, str) and all(isinstance(v, str) for v in definitions.values()),
           "expected SQL strings")
    try:
        payload = _encode([str(path.absolute()), tables, sql, params, definitions])
        _check(len(payload) <= MAX_REQUEST, "oversized query request")
        # -I -S excludes user paths and startup scripts. Only add the trusted
        # host module directory or zipapp, never a project or caller path.
        location = getattr(__spec__.loader, "archive", Path(__file__).parent)
        boot = "import sys; sys.path.append(sys.argv[1]); import query_worker; query_worker._main()"
        env = {"SystemRoot": os.environ["SystemRoot"]} if os.name == "nt" else {}
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-X", "utf8", "-c", boot, str(Path(location).absolute())],
            input=payload, capture_output=True, timeout=TIMEOUT, env=env,
            cwd=Path(sys.executable).parent, close_fds=True)
        _check(not result.returncode and not result.stderr and len(result.stdout) <= MAX_RESULT,
               "incomplete query, check SQL, permissions and limits")
        answer = json.loads(result.stdout)
        if isinstance(answer, dict) and "error" in answer:
            raise ValueError("incomplete query, " + answer["error"])
        _check(isinstance(answer, dict) and answer.keys() == {"columns", "rows", "steps"}
               and isinstance(answer["rows"], list) and isinstance(answer["columns"], list)
               and type(answer["steps"]) is int and 0 < answer["steps"] <= MAX_STEPS,
               "incomplete query worker response")
        return answer
    except (OSError, KeyError, subprocess.SubprocessError) as exc:
        raise ValueError("query worker unavailable or interrupted") from exc
