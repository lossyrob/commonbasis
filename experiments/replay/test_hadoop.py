"""The transfer check is offline. Public archives stay outside the repository."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from changes import changes
from hadoop import CUTOFF, candidates, commit_time
from mailkeys import difference, index, searchable
from view import load, select


def notice(number, minute, title, action="Created", kind="Improvement"):
    return (
        "From MAILER-DAEMON Wed Nov 22 17:13:08 2017\n"
        f"Subject: [jira] [{action}] (HADOOP-{number}) {title}\n"
        f"Message-ID: <{number}@example.org>\n"
        f"Date: Wed, 22 Nov 2017 17:{minute}:01 +0000\n"
        "Received: by list; Wed, 22 Nov 2017 17:13:08 +0000\n\n"
        f"Summary: {title}\nIssue Type: {kind}\n\nExample.\n\n"
    ).encode()


class Selection(unittest.TestCase):
    def test_decode_before_looking_up_tickets(self):
        message = (b"Subject: Other\nContent-Transfer-Encoding: quoted-printable\n\n"
                   b"See HDFS-1=\n2551, also HDFS-12551 and HADOOP-=\n123.\n")
        raw = index([("a", message)])
        decoded = index([("a", searchable(message))])
        self.assertEqual(decoded, {b"HDFS-12551": {"a"}, b"HADOOP-123": {"a"}})
        self.assertEqual(difference(raw, decoded), 1)
        self.assertEqual(difference(decoded, raw), 1)

    def test_use_only_the_first_eligible_original(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "issues"
            path.write_bytes(
                notice(7, 15, "Configuration", kind="New Feature")
                + notice(6, 13, "Default")
                + notice(5, 12, "Permission default")
                + notice(4, 12, "Configuration", action="Updated")
                + notice(3, 12, "Compatibility", kind="Bug")
                + notice(2, 12, "Other issue")
            )
            matches = candidates(path)
            self.assertEqual(matches[0], (CUTOFF, "<6@example.org>", "HADOOP-6"))
            self.assertEqual(matches[1][0].minute, 15)
            self.assertEqual(len(matches), 2)

    def test_commit_sender_zero_offset_requires_an_explicit_zone(self):
        self.assertEqual(commit_time("Wed, 22 Nov 2017 17:13:08 -0000"), CUTOFF)
        with self.assertRaises(ValueError):
            commit_time("Wed, 22 Nov 2017 17:13:08")


ROWS = Path(__file__).with_name("hadoop.jsonl")
BEFORE = "2017-10-18T00:00:00Z"
AFTER = "2017-10-21T00:00:00Z"
FINAL = "2017-11-22T17:13:08Z"
NOTES = "2026-12-17T00:00:00Z"


class Maintenance(unittest.TestCase):
    def setUp(self):
        self.rows = load(ROWS)

    def visible(self, at=FINAL, **kwargs):
        return {r["id"] for r in select(self.rows, "annotated", at, annotations_at=NOTES, **kwargs)}

    def test_reconstruction_never_backdates_investigator_conclusions(self):
        self.assertEqual(select(self.rows, "historical", FINAL), [])
        raw = select(self.rows, "reconstruct", FINAL)
        self.assertTrue(raw)
        self.assertTrue(all(row["kind"] == "source" for row in raw))

    def test_new_patch_reopens_two_checks_and_preserves_the_requests(self):
        delta = changes(self.rows, "annotated", BEFORE, AFTER,
                        notes_start=NOTES, notes_end=NOTES, include_basis=True)
        replacements = [(r["previous"], r["current"]["id"]) for r in delta["replaced"]]
        self.assertEqual(replacements, [("p3", "p4")])
        self.assertEqual(set(delta["absent_assertions"]), {"log3", "help3"})
        self.assertEqual(set(delta["prior_basis"]["help3"]["retained"]), {"askHelp"})
        self.assertTrue({"askHelp", "askLog", "log4", "help4"} <= self.visible(AFTER))

    def test_no_fallback_when_current_patch_is_missing(self):
        ids = self.visible(withhold=["p4"])
        self.assertTrue({"review", "askHelp", "askLog", "proposal", "widened", "job"} <= ids)
        self.assertTrue({"reported", "earlierScope"} <= ids)
        self.assertFalse({"p3", "log3", "help3", "log4", "help4", "fits", "stale"} & ids)

    def test_new_report_can_retire_old_patch_before_we_can_check_the_new_one(self):
        self.assertIn("log3", self.visible("2017-10-20T14:21:06Z"))
        between = self.visible("2017-10-20T14:21:07Z")
        self.assertTrue({"askHelp", "askLog", "reported", "announced"} <= between)
        self.assertFalse({"p3", "p4", "help3", "log3", "help4", "log4", "fits"} & between)
        self.assertIn("log4", self.visible("2017-10-20T14:43:05Z"))
        self.assertEqual(self.visible() - self.visible(withhold=["reply"]),
                         {"reply", "reported", "earlierScope"})

    def test_loss_of_review_is_different_from_loss_of_applicability(self):
        no_review = self.visible(withhold=["review"])
        self.assertTrue({"p4", "proposal", "job", "fits", "stale"} <= no_review)
        self.assertFalse({"askHelp", "widened", "log4", "help4"} & no_review)
        self.assertEqual(self.visible() - self.visible(withhold=["novBase"]), {"novBase", "stale"})
