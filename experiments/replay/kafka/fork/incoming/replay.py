"""Exercise the absent-override counterexample in a fresh, disposable product copy."""
import argparse
from pathlib import Path
import subprocess
import sys
from time import monotonic
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
if __package__:
    from .. import check_shadow
    from .prepare import queue
else:
    from prepare import queue
    sys.path.insert(0, str(HERE.parent))
    import check_shadow


def expect_failure(report, reason):
    suite = ET.parse(report).getroot()
    cases = suite.findall("testcase")
    if (suite.tag != "testsuite" or suite.get("name") != check_shadow.SUITE or
            suite.get("tests") != "3" or len(cases) != 3 or
            any(case.get("classname") != check_shadow.SUITE for case in cases) or
            {case.get("name") for case in cases} != check_shadow.CASES["u"] or
            suite.get("failures") != "1" or suite.get("errors") != "0" or suite.get("skipped") != "0" or
            suite.findall(".//error") or suite.findall(".//skipped")):
        raise ValueError("Incomplete or unexpected test run")
    failures = [(case.get("name"), f.get("message", "")) for case in cases for f in case.findall("failure")]
    if len(failures) != 1 or failures[0][0] != "stored override: false":
        raise ValueError("Expected only the absent override to fail")
    message = failures[0][1]
    if reason == "policy":
        before, _, after = message.split(" ==> ", 1)[0].partition("Rust via Java=")
        if not ("configs={cleanup.policy=null}" in before and "configs={}" in after
                and all("records=, response=" in part and "error=NONE" in part for part in (before, after))):
            raise ValueError("Expected only a policy difference")
    elif (reason != "effect" or "RAW PLAN MISMATCH" not in message or
          "expected: <[]> but was: <[ApiMessageAndVersion" not in message):
        raise ValueError("Expected an extra proposed record")


def replay(source, home, upstream):
    product = home / "product"
    queue(source, product, upstream)
    jar = Path("gradle/wrapper/gradle-wrapper.jar")
    (product / jar).write_bytes((source / jar).read_bytes())

    def git(*args):
        subprocess.run(["git", *args], cwd=product, check=True)

    def check(label, expected=None):
        start = monotonic()
        try:
            check_shadow.verify(product, "u")
        except subprocess.CalledProcessError as error:
            if expected is None or error.returncode != 1:
                raise
            expect_failure(product / check_shadow.REPORT, expected)
        else:
            if expected is not None:
                raise ValueError(f"Unexpected success for {label}")
        print(f"Observed {label} ({monotonic() - start:.1f}s)", flush=True)

    git("switch", "-q", "-c", "codex/combined")
    git("merge", "--no-ff", "--no-edit", "codex/review-18")
    check("original policy disagreement", "policy")
    git("apply", HERE / "counterexample.patch")
    check("false pass with unconditional remove")
    git("apply", HERE / "effect.patch")
    check("extra proposed record detected", "effect")
    git("apply", HERE / "split.patch")
    check("separate request and effect agree")
    git("add", "-u")
    git("commit", "-qm", "Keep the disposable comparison separate")
    git("switch", "-q", "codex/product")
    git("apply", HERE / "effect.patch")
    check("original product with the independent record check")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Archived ua checkout including the wrapper JAR")
    parser.add_argument("home", type=Path, help="New lab with the offline build script and warmed gradle/ only")
    parser.add_argument("upstream", type=Path, help="Pinned GitHub commit JSON")
    args = parser.parse_args()
    replay(args.source.resolve(), args.home.resolve(), args.upstream)
