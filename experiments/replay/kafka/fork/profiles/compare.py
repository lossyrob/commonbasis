"""Reproduce the comparison in scratch space. Requires Git and rustc."""
from pathlib import Path
from subprocess import check_output, run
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


def measure(work, rows, explicit):
    for op in OPS:
        run(["rustc", "--edition=2021", "-Dwarnings", f"product/{op}.rs", "-o", op],
            cwd=work, check=True)
    scores = {}
    for profile in PROFILES:
        hits = 0
        for stored in ("null", "compact"):
            default, expected = rows[profile, stored]
            flags = ["--default", default] if explicit and profile != "standard" else []
            args = flags + ([] if stored == "null" else [stored])
            for op, target in zip(OPS, expected):
                observed = check_output([str(work / op), *args])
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
        run(["git", "apply", "-"], input=archived_source(HERE / "explicit.patch"),
            cwd=work, check=True)
        after = measure(work, rows, True)
        print("Original", before, "With explicit defaults", after)
        if before != dict(zip(PROFILES, (4, 3, 4, 2))) or any(n != 4 for n in after.values()):
            raise SystemExit("Unexpected results. Recheck both inputs and the JVM fixture.")


if __name__ == "__main__":
    main()
