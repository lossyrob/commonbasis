"""Offline report checks. The actual Java and Rust runs require the pilot lab."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from kafka.fork import check_shadow
from kafka.fork.incoming import replay


SUITE = "org.apache.kafka.controller.TopicDeleteShadowTest"
REPORT = f"""<testsuite name="{SUITE}" tests="2" failures="0" errors="0" skipped="0">
<testcase classname="{SUITE}" name="detectsPolicyOnlyMismatchDespiteEqualRejectedResults()"/>
<testcase classname="{SUITE}" name="matchesWithAndWithoutAnOverride()"/>
<system-out>Match for override=null: Observation
Match for override=compact: Observation</system-out>
</testsuite>"""


class ShadowEvidence(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.product = Path(folder.name)
        self.report = self.product / check_shadow.REPORT
        self.report.parent.mkdir(parents=True)
        self.report.write_text(REPORT)

    def test_successful_command_with_no_new_report_leaves_comparison_open(self):
        with patch.object(check_shadow.subprocess, "run") as run:
            with self.assertRaises(FileNotFoundError):
                check_shadow.verify(self.product, "v")
            run.assert_called_once_with(["sh", "product/shadow/run.sh", "--rerun"],
                                        cwd=self.product, check=True)

    def test_both_observations_and_the_correct_checks_must_run(self):
        check_shadow.check_report(self.report, "v")
        with self.assertRaises(ValueError):
            check_shadow.check_report(self.report, "u")
        for changed in [
            REPORT.replace('skipped="0"', 'skipped="1"'),
            REPORT.replace('Override()"/>', 'Override()"><skipped/></testcase>'),
            REPORT.replace("override=null", "override=compact"),
            REPORT.replace("Match for override=compact: Observation", ""),
            REPORT.replace("detectsPolicyOnlyMismatch", "unrelatedTest"),
            REPORT.replace('failures="0"', 'failures="1"'),
        ]:
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.report.write_text(changed)
                check_shadow.check_report(self.report, "v")

    def test_only_the_expected_counterexample_counts(self):
        root = ET.Element("testsuite", name=SUITE, tests="3", failures="1", errors="0", skipped="0")
        cases = {name: ET.SubElement(root, "testcase", name=name, classname=SUITE)
                 for name in check_shadow.CASES["u"]}
        absent = cases["stored override: false"]
        failure = ET.SubElement(absent, "failure")
        tree = ET.ElementTree(root)
        for reason, message in [
            ("policy", "Java records=, response=error=NONE configs={cleanup.policy=null} "
                       "Rust via Java=records=, response=error=NONE configs={}"),
            ("effect", "RAW PLAN MISMATCH expected: <[]> but was: <[ApiMessageAndVersion"),
        ]:
            failure.set("message", message)
            tree.write(self.report)
            replay.expect_failure(self.report, reason)
            with self.assertRaises(ValueError):
                replay.expect_failure(self.report, "effect" if reason == "policy" else "policy")
        for corruption in ("unrelated", "neighbor", "skipped"):
            if corruption == "unrelated":
                failure.set("message", "compilation failed")
            elif corruption == "neighbor":
                failure.set("message", message)
                absent.remove(failure)
                cases["stored override: true"].append(failure)
            else:
                cases["stored override: true"].remove(failure)
                absent.append(failure)
                ET.SubElement(cases["stored override: true"], "skipped")
            tree.write(self.report)
            with self.subTest(corruption=corruption), self.assertRaises(ValueError):
                replay.expect_failure(self.report, "effect")
