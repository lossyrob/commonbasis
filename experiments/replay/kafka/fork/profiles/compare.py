"""Reproduce the comparison in scratch space. Requires Git and rustc."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PROFILES = ("standard", "compact,delete", "delete,compact", "compact")
OPS = ("append", "subtract")


def archived_source(source):
    """Reconstruct the LF bytes used in this run, even in an older CRLF checkout."""
    return source.read_bytes().replace(b"\r\n", b"\n")


def read_oracle(path):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        profile, default, current, append, subtract, end = line.split("\t")
        key = profile, current
        if end != "END" or default != ("delete" if profile == "standard" else profile):
            raise ValueError("wrong schema default or incomplete row")
        if key in rows:
            raise ValueError("duplicate case")
        rows[key] = default, (append, subtract)
    if set(rows) != {(p, s) for p in PROFILES for s in ("null", "compact")}:
        raise ValueError("incomplete or unexpected case")
    return rows


def check_trace(trace, default, stored):
    value = default if stored == "null" else stored
    expected = f"{default}\t{stored}\tcompact\t{value}\n".encode()
    if trace != expected:
        raise ValueError(f"unexpected planner inputs {trace!r}, expected {expected!r}")


def instrument(source, op):
    # Trace the effective value in a second scratch build. Keep the submitted build intact.
    marker = "    let base = stored_override.unwrap_or(schema_default);"
    if source.count(marker) != 1:
        raise ValueError("check how the repaired candidate chooses its input")
    trace = ('    eprintln!("{}\\t{}\\t{}\\t{}", schema_default, '
             'stored_override.unwrap_or("null"), ' + op.upper() + '_OPERAND, base);')
    return source.replace(marker, marker + "\n" + trace)


def build(work, path, name):
    run(["rustc", "--edition=2021", "-Dwarnings", path, "-o", name],
        cwd=work, check=True)


def measure(work, rows, explicit):
    for op in OPS:
        path = work / "product" / (op + ".rs")
        build(work, path, op)
        if explicit:
            traced = work / (op + "_inputs.rs")
            traced.write_text(instrument(path.read_text(), op), encoding="utf-8")
            build(work, traced, op + "_inputs")
    scores = {}
    for profile in PROFILES:
        hits = 0
        for stored in ("null", "compact"):
            default, expected = rows[profile, stored]
            flags = ["--default", default] if explicit and profile != "standard" else []
            args = flags + ([] if stored == "null" else [stored])
            for op, target in zip(OPS, expected):
                observed = run([work / op, *args], capture_output=True, check=True).stdout
                if explicit:
                    trace = run([work / (op + "_inputs"), *args], capture_output=True, check=True)
                    check_trace(trace.stderr, default, stored)
                    if trace.stdout != observed:
                        raise ValueError("input trace changed the candidate")
                match = observed == (target + "\n").encode("utf-8")
                print(op, args, "JVM", profile, repr(target), "Rust", repr(observed), match)
                hits += match
        scores[profile] = hits
    return scores


def main():
    rows = read_oracle(HERE / "oracle.tsv")
    with TemporaryDirectory() as scratch:
        work = Path(scratch).resolve()
        product = work / "product"
        product.mkdir()
        original = HERE.parent / "instance/submissions/fir.rs"
        (product / "append.rs").write_bytes(archived_source(original))
        (product / "subtract.rs").write_bytes(archived_source(HERE / "subtract.rs"))
        before = measure(work, rows, False)
        run(["git", "init", "--quiet"], cwd=work, check=True)
        run(["git", "apply", "-"], input=archived_source(HERE / "explicit.patch"),
            cwd=work, check=True)
        after = measure(work, rows, True)
        print("Original", before, "With explicit defaults", after)
        if before != dict(zip(PROFILES, (4, 3, 4, 2))) or any(n != 4 for n in after.values()):
            raise SystemExit("Unexpected results. Recheck both inputs and the JVM fixture.")


if __name__ == "__main__":
    main()
