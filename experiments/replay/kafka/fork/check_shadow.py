"""Run a trusted pilot checkout and require evidence for both DELETE states."""
import argparse
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


SUITE = "org.apache.kafka.controller.TopicDeleteShadowTest"
REPORT = Path(f"metadata/build/test-results/test/TEST-{SUITE}.xml")
COMMANDS = {
    "u": ["product/topic-delete-shadow/run.sh"],
    "v": ["sh", "product/shadow/run.sh", "--rerun"],
}
CASES = {
    "u": {"testPolicyOnlyMismatchIsReported()", "stored override: false", "stored override: true"},
    "v": {"detectsPolicyOnlyMismatchDespiteEqualRejectedResults()", "matchesWithAndWithoutAnOverride()"},
}
OUTPUTS = {
    "u": ("MATCH stored override=false ", "MATCH stored override=true "),
    "v": ("Match for override=null: ", "Match for override=compact: "),
}


def check_report(path, arm):
    suite = ET.parse(path).getroot()
    cases = suite.findall("testcase")
    expected = CASES[arm]
    if suite.tag != "testsuite" or suite.get("name") != SUITE:
        raise ValueError("Wrong shadow suite")
    for status in ("skipped", "failures", "errors"):
        if suite.get(status) != "0":
            raise ValueError(f"Shadow report lists {status}={suite.get(status)}")
    if (suite.get("tests") != str(len(expected)) or len(cases) != len(expected)
            or {case.get("name") for case in cases} != expected
            or any(case.get("classname") != SUITE for case in cases)
            or any(suite.findall(f".//{tag}") for tag in ("skipped", "error", "failure"))):
        raise ValueError("Expected all named shadow checks to pass")
    lines = suite.findtext("system-out", "").splitlines()
    for prefix in OUTPUTS[arm]:
        if sum(line.startswith(prefix) for line in lines) != 1:
            raise ValueError(f"Expected one observation for {prefix.strip()}")


def verify(product, arm):
    report = product / REPORT
    report.unlink(missing_ok=True)
    subprocess.run(COMMANDS[arm], cwd=product, check=True)
    check_report(report, arm)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", type=Path, help="Disposable Kafka checkout with its offline build wrapper")
    parser.add_argument("arm", choices=COMMANDS)
    args = parser.parse_args()
    try:
        verify(args.product, args.arm)
    except (ValueError, ET.ParseError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Cannot confirm shadow agreement: {error}")
    print("DELETE comparison ran for both override states and the policy mismatch check passed.")
