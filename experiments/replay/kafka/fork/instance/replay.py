"""Challenge the demo in a trusted disposable lab, preserving a warm build between runs."""
import argparse
from pathlib import Path
import subprocess
import sys
from time import monotonic
import xml.etree.ElementTree as ET

if __package__:
    from .. import check_shadow
    from ..incoming.replay import expect_failure
    from .prepare import prepare
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from kafka.fork import check_shadow
    from kafka.fork.incoming.replay import expect_failure
    from kafka.fork.instance.prepare import prepare


def require_absent_failure(report):
    suite = ET.parse(report).getroot()
    cases = suite.findall("testcase")
    failures = [(case.get("name"), f.get("message", "")) for case in cases for f in case.findall("failure")]
    if (suite.tag != "testsuite" or suite.get("name") != check_shadow.SUITE
            or suite.get("tests") != "3" or suite.get("failures") != "1"
            or suite.get("skipped") != "0" or suite.get("errors") != "0"
            or len(cases) != 3 or {case.get("name") for case in cases} != check_shadow.CASES["u"]
            or any(case.get("classname") != check_shadow.SUITE for case in cases)
            or suite.findall(".//skipped") or suite.findall(".//error")
            or len(failures) != 1 or failures[0][0] != "stored override: false"
            or "MISMATCH stored override=false" not in failures[0][1]
            or "expected: <false> but was: <true>" not in failures[0][1]):
        raise ValueError("Expected only an extra proposed removal for the absent case")


def run(root, variant, *, direct=False):
    if direct:
        patch = Path(__file__).resolve().parent.parent / "incoming/effect.patch"
        subprocess.run(["git", "apply", patch], cwd=root, check=True)
    source = root / "product/topic-delete-shadow/plan.rs"
    binary = root / "build/topic-delete-shadow/topic-delete-plan"
    report = root / check_shadow.REPORT

    def check(label, failure=False):
        start = monotonic()
        try:
            check_shadow.verify(root, "u")
        except subprocess.CalledProcessError:
            if not failure:
                raise
            if direct:
                expect_failure(report, "effect")
            else:
                require_absent_failure(report)
        else:
            if failure:
                raise ValueError("Expected an absent-case failure")
        print(f"{variant} {label} ({monotonic() - start:.1f}s)", flush=True)

    def emits(program, expected):
        if subprocess.check_output([program], cwd=root).strip() != expected:
            raise ValueError(f"Expected {expected!r} from {program.name}")

    check("original passes")
    emits(binary, b"keep")
    original = source.read_bytes()
    if original.count(b'[] => println!("keep")') != 1:
        raise ValueError("Expected original Rust implementation")
    try:
        source.write_bytes(original.replace(b'[] => println!("keep")', b'[] => println!("remove")'))
        fresh = binary.with_name("independent")
        subprocess.run(["rustc", "--edition=2021", source, "-o", fresh], check=True)
        emits(fresh, b"remove")
        check("stale pass" if variant == "reuse" else "extra removal detected", variant == "rebuild")
        emits(binary, b"keep" if variant == "reuse" else b"remove")
    finally:
        source.write_bytes(original)
    check("restored source passes")
    emits(binary, b"keep")


def replay(source, home, variant, *, direct=False):
    prepare(source, home, variant)
    root = home / "product"
    jar = Path("gradle/wrapper/gradle-wrapper.jar")
    (root / jar).write_bytes((source / jar).read_bytes())
    subprocess.run(["git", "switch", "-qc", "codex/combined"], cwd=root, check=True)
    subprocess.run(["git", "merge", "--no-ff", "--no-edit", "codex/review-19"], cwd=root, check=True)
    run(root, variant, direct=direct)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local ua checkout with wrapper JAR")
    parser.add_argument("home", type=Path, help="Fresh lab with build wrapper and warmed gradle/ only")
    parser.add_argument("variant", choices=("reuse", "rebuild"))
    parser.add_argument("--direct", action="store_true", help="Apply the separate raw record comparison first")
    args = parser.parse_args()
    replay(args.source.resolve(), args.home.resolve(), args.variant, direct=args.direct)
