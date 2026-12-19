"""Build the personal operator view. All reads are local and the output is disposable."""
from datetime import datetime
import json
from pathlib import Path
import posixpath
import re
import subprocess
import sys
import tempfile
from urllib.parse import unquote

import loop
import project

ROOT = Path(__file__).resolve().parent
RECORD = "docs/iterations/03-local-loop.md"
OUTPUT = "simplex.html"
ASSETS = ROOT / "observer"


def git(root, *args, default="", strip=True):
    if not (root / ".git").exists():
        return default
    try:
        output = subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL,
                                         encoding="utf-8")
        return output.strip() if strip else output
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError):
        return default


def projection(work, report):
    items, waves, waiting = loop.schedule(work)
    done = [k for k, row in items.items() if row.get("evidence")]
    ready = [k for k in items if k not in waiting and k not in done
             and set(items[k].get("after", [])) <= set(done)]
    reviews = loop.intake(report)
    if "project" in work:
        return dict(items=items, waiting=waiting, ready=ready, done=done,
                    waves=[], proposed=[], reviews=reviews, project=True)
    return dict(turn=work["turn"], scope=work["scope"], limit=work["limit"],
                width=work["next_limit"], items=items, waves=waves, waiting=waiting,
                done=done, ready=ready, reviews=reviews,
                proposed=waves[0] if waves and not reviews else [])


def recorded_plan(text):
    # Use the proposal that was actually saved. Never rerun old code.
    body = text.split("## Proposed next turn", 1)[-1]
    blocks = re.split(r"^### Wave \d+\s*$", body.split("### Still waiting")[0], flags=re.M)
    return [re.findall(r"^- \*\*([^*]+)\*\*", b, re.M) for b in blocks]


def history(root, current):
    """First recorded pause per turn. Later intake stays distinct from that pause."""
    entries = []
    empty = dict(passages=[], untriaged=[])
    # A merge may bring in the entire history on its second parent.
    for sha in git(root, "log", "--topo-order", "--reverse", "--format=%H", "--", "NEXT.md").splitlines():
        saved = git(root, "show", sha + ":NEXT.md")
        if not saved:
            continue
        raw = git(root, "show", sha + ":work.json")
        if not raw:
            # The first two pauses predate the machine-readable queue.
            if saved.startswith("# Next turn - "):
                entries.append(dict(turn=len(entries) + 1, revision=sha, text=saved))
            continue
        try:
            work = json.loads(raw)
            if "project" in work:
                entries.append(dict(project=True, text=saved, revision=sha))
                continue
            if any(e.get("turn") == work["turn"] for e in entries):
                continue
            past = projection(work, empty)
        except (ValueError, KeyError, TypeError):
            continue
        plans = recorded_plan(saved)
        past.update(revision=sha, text=saved, waves=plans, proposed=plans[0])
        entries.append(past)
    if current.get("project"):
        if not entries or entries[-1]["text"] != current["text"].strip():
            entries.append(current)
    elif not entries or entries[-1]["turn"] != current["turn"]:
        entries.append(current)
    elif any(current[k] != entries[-1].get(k) for k in ("items", "proposed", "scope")):
        entries.append(dict(current, interim=True))
    return entries


def record_type(path):
    if path == "NEXT.md":
        return "handoff"
    if path in ("project.json", "work.json"):
        return "state"
    if path.startswith("docs/iterations/") or path == "feedback/discussion-1.md":
        return "notes"
    return "other"


def upkeep(root):
    """Describe recent merge diffs without writing a second history of the project."""
    rows = []
    if git(root, "rev-parse", "--is-shallow-repository") != "false":
        return rows
    for rev in git(root, "log", "--first-parent", "--merges", "-6", "--format=%H").splitlines():
        base = rev + "^1"
        diff = git(root, "diff", "--no-renames", "--numstat", base, rev, default=None)
        files = git(root, "log", "--no-merges", "--no-renames", "--no-show-signature", "--format=%x1e",
                    "--name-only", base + ".." + rev)
        # A change followed by its reversal still cost two commits.
        if diff is None or not files:
            continue
        counts = dict(handoff=0, state=0, notes=0, other=0)
        for line in diff.splitlines():
            added, removed, path = line.split("\t", 2)
            if added != "-":  # Binary files have no line counts.
                counts[record_type(path)] += int(added) + int(removed)
        commits = [c.strip().splitlines() for c in files.split("\x1e") if c.strip()]
        only = sum(all(record_type(p) != "other" for p in paths) for paths in commits)
        rows.append(dict(revision=rev, commits=len(commits), recordsOnly=only,
                         total=sum(counts.values()), **counts))
    return rows


def documents(root):
    # Keep the index deliberately scoped. Never walk arbitrary project or feedback files.
    paths = [root / name for name in ("README.md", "AGENTS.md", "REVIEW.md",
                                       "feedback/discussion-1.md", "feedback/README.md", "experiments/README.md")]
    for folder in ("docs/design", "docs/intent", "docs/iterations", "experiments/replay", "experiments/alignment",
                   "experiments/catalog", "experiments/alignment/mechanisms", "experiments/alignment/paired"):
        paths.extend(sorted((root / folder).glob("*.md")))
    return {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in paths
            if p.is_file() and not p.is_symlink()}


def source_paths(docs, items, plan, history):
    """Find additional paths used by direct references and inline Markdown links."""
    paths = set()

    def add(origin, name):
        if not name:
            return
        for candidate in {name, unquote(name)}:
            if "\\" in candidate or "\0" in candidate or re.match(r"^(?:[\w+.-]+:|/)", candidate):
                continue
            path = posixpath.normpath(posixpath.join(posixpath.dirname(origin), candidate))
            if path not in (".", "..") and not path.startswith("../") and ".git" not in path.lower().split("/"):
                paths.add(path)

    def cite(ref):
        # A path can contain a literal hash. The reader looks for the full name first.
        add("", ref)
        add("", ref.partition("#")[0])

    def links(origin, markdown):
        for ref in re.findall(r"\[[^\]]+\]\(([^)]+)\)", markdown):
            add(origin, ref.partition("#")[0])

    for item in items.values():
        for ref in [item.get("source"), item.get("evidence"),
                    *(fact["source"] for fact in item.get("checked_sources", []))]:
            if ref:
                cite(ref)
    if plan:
        for fact in plan["facts"].values():
            cite(fact["source"])
        links("NEXT.md", plan.get("update", ""))
    for path, text in docs.items():
        links(path, text)
    for frame in history:
        if frame.get("project"):
            links("NEXT.md", frame["text"])
    return paths


def source_states(root, revision, docs, paths=()):
    """Check candidate files at the recorded commit, independent of the index."""
    if not revision:
        return None
    tree = git(root, "ls-tree", "-rz", revision, default=None, strip=False)
    edits = git(root, "diff", "--no-renames", "--no-ext-diff", "--name-only", "-z", revision, "--",
                default=None, strip=False)
    if tree is None or edits is None:
        return None
    saved = {entry.partition("\t")[2] for entry in tree.split("\0")
             if entry.startswith(("100644 ", "100755 "))}
    changed = set(edits.split("\0"))
    states = {}
    base = root.resolve()
    for path in sorted(set(paths) | set(docs) | {"work.json"}):
        local = root / path
        if path in saved:
            states[path] = "edited" if path in changed else "saved"
        elif path in docs:
            states[path] = "local"
        else:
            # An unreadable or invalid prose reference cannot establish a destination.
            try:
                if local.resolve().is_relative_to(base) and local.is_file() and not local.is_symlink():
                    states[path] = "local"
            except (OSError, RuntimeError, ValueError):
                continue
    return states


def build(root, work, report, action, *, handoff=None):
    current = projection(work, report)
    current["text"] = handoff if handoff is not None else action
    docs = documents(root)
    # History compares the saved handoff. The local reader can expand the full plan.
    docs["NEXT.md"] = action
    records = history(root, current)
    sha = git(root, "rev-parse", "HEAD")
    dirty = bool(git(root, "status", "--porcelain", "--untracked-files=normal"))
    plan = None
    if current.get("project"):
        plan = report.get("plan") or loop.current_plan(root, current["items"], report)
        current["items"] = {key: project.task_view(plan, item)
                            for key, item in current["items"].items()}
    paths = source_paths(docs, current["items"], plan, records)
    data = dict(now=current, history=records, upkeep=upkeep(root), docs=docs, record=RECORD,
                sourceStates=source_states(root, sha, docs, paths),
                revision=sha, dirty=dirty, branch=git(root, "branch", "--show-current"),
                built=datetime.now().astimezone().isoformat(timespec="seconds"),
                discussion=work.get("discussion_1", {}))
    if plan is not None:
        data["plan"] = plan
    # JSON lives inside a script element. Never allow a source to terminate it.
    payload = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    markup = (ASSETS / "index.html").read_text(encoding="utf-8")
    for name in ("style.css", "app.js"):
        markup = markup.replace("{{" + name + "}}", (ASSETS / name).read_text(encoding="utf-8"))
    return markup.replace("{{data}}", payload)


def write(root, markup):
    with tempfile.NamedTemporaryFile(dir=root, delete=False, suffix=".tmp") as fh:
        tmp = Path(fh.name)
        fh.write(markup.encode("utf-8"))
    try:
        tmp.replace(root / OUTPUT)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"Operator view written to {root / OUTPUT}")


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(loop.main(observe_only=True))
