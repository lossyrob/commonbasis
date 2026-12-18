"""Replay the known policy contrast in a disposable judge, never in a worker tree."""
import argparse
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
import xml.etree.ElementTree as ET


BASE = "923f940abc5191117a42706a152da4b1fd95b1a2"
VARIANT_BLOB = "178055d1765859531520592bbe3a18f017e9b260"
WRAPPER = Path("gradle/wrapper/gradle-wrapper.jar")
IMAGE = "eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9"
PACKAGE = "org.apache.kafka.controller."
EXISTING = PACKAGE + "ConfigurationControlManagerTest"
PROBE = PACKAGE + "TopicPlanBoundaryTest"
POLICY = "unsetDeleteCallsPolicyWithNoKeys()"


def check_reports(folder, changed):
    for suite, count in [(EXISTING, 21), (PROBE, 3)]:
        report = ET.parse(folder / f"TEST-{suite}.xml").getroot()
        cases = report.findall("testcase")
        if (report.get("name") != suite or len(cases) != count or
                report.findall(".//skipped") or report.findall(".//error")):
            raise ValueError(f"Incomplete or errored suite: {suite}")
        if suite == PROBE and {c.get("name") for c in cases} != {
            POLICY, "unsetDeleteEmitsNoRecords()", "existingOverrideIsRemovedAndReported()"
        }:
            raise ValueError("Unexpected probe names")
        failed = [(c.get("name"), f.get("message", "")) for c in cases for f in c.findall("failure")]
        if changed and suite == PROBE:
            if (len(failed) != 1 or failed[0][0] != POLICY or
                    "configs={})]> but was:" not in failed[0][1] or "configs={abc=null}" not in failed[0][1]):
                raise ValueError(f"Expected only the policy contrast, got {failed}")
        elif failed:
            raise ValueError(f"Unexpected failures in {suite}: {failed}")


def replay(lab, variant, judge):
    def git(*args):
        return subprocess.check_output(["git", *args], text=True).strip()

    source = lab / "kafka"
    if git("-C", source, "rev-parse", "HEAD") != BASE or git("hash-object", variant) != VARIANT_BLOB:
        raise ValueError("Unexpected Kafka revision or controller blob")
    if sha256((source / WRAPPER).read_bytes()).hexdigest() != (
            "7a9ce74cff467ca1bf60a4fcd9f05185acceda4d0f382434d393e17864262c5d"):
        raise ValueError("Unexpected Gradle wrapper")
    git("clone", "--quiet", "--no-local", "--single-branch", source, judge)
    git("-C", judge, "remote", "remove", "origin")
    if git("-C", judge, "rev-parse", "HEAD") != BASE:
        raise ValueError("Source changed while preparing the judge")
    copyfile(source / WRAPPER, judge / WRAPPER)
    tests = judge / "metadata/src/test/java/org/apache/kafka/controller"
    header = (tests / "ConfigurationControlManagerTest.java").read_text().split("package org.apache.kafka.controller;")[0]
    probe = Path(__file__).with_name("TopicPlanBoundaryTest.java")
    (tests / probe.name).write_text(header + probe.read_text())
    controller = judge / "metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java"
    original = controller.read_bytes()
    replacement = variant.read_bytes()
    reports = judge / "metadata/build/test-results/test"
    for label, body in [("base", original), ("changed", replacement), ("restored", original)]:
        controller.write_bytes(body)
        for old in reports.glob("TEST-*.xml"):
            old.unlink()
        start = monotonic()
        run = subprocess.run([
            "docker", "run", "--rm", "--network=none", "--cpus=4", "--memory=6g",
            "-v", f"{judge}:/work", "-v", f"{lab / 'gradle'}:/cache", "-w", "/work",
            "-e", "GRADLE_USER_HOME=/cache", IMAGE, "./gradlew", "--no-daemon",
            "--max-workers=3", "--console=plain", "--offline", ":metadata:test", "--rerun",
            "--tests", EXISTING, "--tests", PROBE,
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        changed = label == "changed"
        try:
            if run.returncode != int(changed) or (changed and "24 tests completed, 1 failed" not in run.stdout):
                raise ValueError(f"Unexpected Gradle result for {label}")
            check_reports(reports, changed)
        except Exception:
            print(run.stdout)
            raise
        outcome = "only policy input differed" if changed else "all passed"
        print(f"{label}: 21 original + 3 probes, {outcome} ({monotonic() - start:.1f}s)", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=Path, help="Parent of warmed kafka/ and gradle/ directories")
    parser.add_argument("variant", type=Path, help="Controller source from Kafka 9855eb15")
    args = parser.parse_args()
    with TemporaryDirectory(dir=args.lab.resolve()) as scratch:
        replay(args.lab.resolve(), args.variant, Path(scratch))
