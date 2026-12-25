"""Local fork, ordinary Git and the real project engine. No Kafka build needed."""
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import unittest

import project
from experiments.git_fixture import isolate_git
from kafka.fork.instance import replay, resume, status


HERE = Path(status.__file__).resolve().parent


class ForkStatus(unittest.TestCase):
    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def setUp(self):
        isolate_git(self)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Local test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgSign", "false")
        self.git("switch", "-qc", "codex/product")
        self.state = project.load(HERE)
        for name, fact in self.state["facts"].items():
            path = self.root / fact["source"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
            fact["sha256"] = sha256(name.encode()).hexdigest()
        entry = self.state["commitments"]["execution"]
        probe = entry["probes"]["ran"]
        probe["finding"]["reviewed"] = project.probe_review(entry, probe, self.state["facts"])
        self.queue = self.root / "product/reviews.md"
        self.queue.write_text("# Product reviews\nOpen · codex/review-19 · Tooling\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "Base")
        self.git("switch", "-qc", "codex/review-19")
        self.runner = self.root / self.state["facts"]["runner"]["source"]
        self.runner.write_text("edit")
        self.git("commit", "-qam", "Move the executable")
        self.git("switch", "-q", "codex/product")

    def test_recheck_only_the_affected_proposal_and_respect_withdrawal(self):
        (_, current), (_, proposal) = status.snapshots(self.root, self.state)
        self.assertEqual(current["order"], [])
        self.assertEqual(proposal["order"], ["execution"])
        self.assertEqual(proposal["rows"][-1]["probes"]["ran"]["status"], "Recheck")
        self.assertEqual(current["rows"][-1]["probes"]["ran"]["status"], "Answered")
        original = self.queue.read_text(encoding="utf-8")
        self.queue.write_text(original.replace("Open", "Withdrawn"), encoding="utf-8")
        output = status.report(self.root, self.state)
        self.assertIn("Withdrawn codex/review-19", output)
        self.assertNotIn("Recheck", output)
        self.runner.unlink()
        self.assertIn("missing or ambiguous", status.report(self.root, self.state))

    def test_do_not_report_a_quiet_queue_on_an_unsupported_or_duplicate_entry(self):
        original = self.queue.read_text(encoding="utf-8")
        entry = original.splitlines()[1]
        for bad, reason in (
            (original.replace("Open", "Unknown"), "Unrecognized or repeated review: Unknown · codex/review-19 · Tooling"),
            (original + entry, "Unrecognized or repeated review: Open · codex/review-19 · Tooling"),
            ("", "Review queue missing or unreadable"),
        ):
            with self.subTest(reason=reason):
                self.queue.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError) as caught:
                    status.report(self.root, self.state)
                self.assertEqual(str(caught.exception), reason)

    def test_older_proposal_does_not_delete_later_work_but_actual_deletion_counts(self):
        updated = resume.resume(self.state)
        self.assertNotIn("append", self.state["facts"])
        candidate = self.root / "product/append.rs"
        candidate.write_bytes((HERE / "submissions/fir.rs").read_bytes())
        self.git("add", "product/append.rs")
        self.git("commit", "-qm", "Later standalone work")
        self.git("switch", "-qc", "codex/review-20")
        self.git("rm", "product/append.rs")
        self.git("commit", "-qm", "Drop the candidate")
        self.git("switch", "-q", "codex/product")
        with self.queue.open("a", encoding="utf-8") as f:
            f.write("Open · codex/review-20 · Drop candidate\n")
        current, older, removal = status.report(self.root, updated).split("Proposal only")
        self.assertIn("Compare APPEND responses", current)
        self.assertNotIn("missing or ambiguous", current)
        self.assertIn("run.sh", older)
        self.assertNotIn("append.rs", older)
        self.assertIn("append.rs (missing or ambiguous", removal)
        self.assertNotIn("run.sh", removal)
        candidate.write_text("a different candidate")
        self.assertIn("append.rs (changed)", status.report(self.root, updated).split("Proposal only")[0])

    def test_change_within_one_condition_does_not_blame_another_source(self):
        self.git("switch", "-q", "codex/review-19")
        (self.root / self.state["facts"]["list"]["source"]).write_text("new planner")
        self.git("commit", "-qam", "Also edit the Java planner")
        self.git("switch", "-q", "codex/product")
        updated = resume.resume(self.state)
        current, proposal = status.report(self.root, updated).split("Proposal only")
        self.assertIn("append.rs (missing or ambiguous", current)
        self.assertIn("IncrementalConfigListPlanner", proposal)
        self.assertNotIn("append.rs", proposal)

    def test_expected_failure_requires_the_specific_case_and_assertion(self):
        report = self.root / "result.xml"
        name = replay.check_shadow.SUITE
        cases = "".join(f'<testcase name="{case}" classname="{name}">' +
                        ('<failure message="MISMATCH stored override=false expected: &lt;false&gt; but was: '
                         '&lt;true&gt;"/>' if case == "stored override: false" else "") + "</testcase>"
                        for case in replay.check_shadow.CASES["u"])
        xml = f'<testsuite name="{name}" tests="3" failures="1" errors="0" skipped="0">{cases}</testsuite>'
        report.write_text(xml)
        replay.require_absent_failure(report)
        for bad in (xml.replace("MISMATCH", "OTHER"), xml.replace("override: false", "override: true"),
                    xml.replace('skipped="0"', 'skipped="1"')):
            report.write_text(bad)
            with self.assertRaises(ValueError):
                replay.require_absent_failure(report)
