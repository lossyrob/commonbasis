"""Synthetic ticket histories and local checks on archived research evidence."""
import csv
from datetime import timedelta
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from intake.window import COLUMNS, EPOCH, as_of, export, instant, recover


def event(t, fields=None, old=""):
    micros = t * 1_000_000
    return {
        "date": micros, "fields": fields or {}, "permanent": True, "cnum": t,
        "comment_history": {"0": {"date": micros, "comment": old}},
    }


def page(events, **overrides):
    values = dict.fromkeys(COLUMNS, "")
    values.update(id=1, time="1970-01-01T00:00:10Z", component="forms",
                  status="closed", stage="Accepted", description="new", summary="a\nb")
    values.update(overrides)
    return f"var old_values={json.dumps(values)};\nvar changes={json.dumps(events)};\n"


class Intake(unittest.TestCase):
    def setUp(self):
        self.at = EPOCH + timedelta(seconds=20)
        comment = event(15, old="original")
        comment["comment_history"]["1"] = {"date": 22_000_000, "comment": "edited"}
        self.source = page([
            comment,
            event(20, {"description": {"old": "draft", "new": "new"}}, "current"),
            event(21, {"status": {"old": "new", "new": "closed"},
                       "stage": {"old": "Unreviewed", "new": "Accepted"}}, "outcome"),
        ])

    def test_past_comment_and_reopened_fields_at_boundary(self):
        row = as_of(self.source, self.at)
        self.assertEqual([c["text"] for c in row["comments"]], ["original", "current"])
        self.assertEqual((row["stage"], row["status"]), ("Unreviewed", "new"))
        self.assertEqual(row["description"], "new")
        previous = as_of(self.source, self.at - timedelta(microseconds=1))
        self.assertEqual(previous["description"], "draft")
        self.assertIsNone(as_of(self.source, EPOCH))

    def test_later_view_is_independent(self):
        later = as_of(self.source, self.at + timedelta(seconds=2))
        self.assertEqual(later["status"], "closed")
        self.assertEqual([c["text"] for c in later["comments"]], ["edited", "current", "outcome"])
        self.assertNotIn("edited", json.dumps(as_of(self.source, self.at)))

    def test_untrustworthy_history_fails(self):
        hidden = event(11)
        hidden["comment_history"] = {}
        for events in ([event(12), event(11)], [hidden],
                       [event(21, {"status": {"old": "new", "new": "other"}})]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                as_of(page(events), self.at)

    def test_numbered_input_and_export_scope(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "1").write_text(self.source)
            (root / "2").write_text(page([], id=2, component="templates"))
            (root / "3").write_text(page([], id=3))
            rows = recover(root, 1, 3, self.at)
            out = root / "out"
            export(rows, out)
            self.assertEqual({p.name for p in out.iterdir()}, {"1.json", "3.json", "index.tsv"})
            self.assertEqual(len((out / "index.tsv").read_text().splitlines()), 4)
            with self.assertRaises(FileExistsError):
                export(rows, out)
            with self.assertRaises(FileNotFoundError):
                recover(root, 1, 4, self.at)
            (root / "2").write_text(self.source)
            with self.assertRaises(ValueError):
                recover(root, 1, 3, self.at)


RECORDS = Path(__file__).parent / "intake" / "records"


class Evidence(unittest.TestCase):
    def test_archived_copies_of_pending_sources(self):
        handoff = json.loads((RECORDS / "client.json").read_text())
        paths = handoff["archive_paths"]
        self.assertEqual(set(paths), {item["source"] for item in handoff["items"]})
        for receipt in handoff["items"]:
            with self.subTest(event=receipt["event"]):
                name = paths[receipt["source"]]
                self.assertEqual(Path(name).name, name)
                source = RECORDS / name
                self.assertEqual(receipt["state"], "pending")
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                                 receipt["source_revision"])

    def test_later_challenge_is_in_a_new_scan(self):
        handoff = json.loads((RECORDS / "client.json").read_text())
        self.assertTrue(handoff["original_unchanged"])
        pages = handoff["scans"]
        through = pages["page"]["through"]
        self.assertEqual(pages["rest"]["through"], through)
        earlier = pages["page"]["events"] + pages["rest"]["events"]
        self.assertEqual(earlier, list(range(1, through + 1)))
        self.assertEqual(earlier + pages["delta"]["events"], pages["all"]["events"])
        challenge, = pages["delta"]["events"]
        self.assertEqual(handoff["items"][challenge - 1]["relation"], {"challenges": 1})

    def test_comparisons_have_dated_sources(self):
        boundary = instant("2025-05-27T14:01:00Z")
        with (RECORDS / "proposals.tsv").open(newline="") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        self.assertEqual(len({r["pr"] for r in rows}), len(rows))
        for row in rows:
            with self.subTest(pr=row["pr"]):
                self.assertLessEqual(instant(row["created"]), boundary)
                if row["closed"] != "-":
                    self.assertGreater(instant(row["closed"]), boundary)
                if row["lock"] == "-":
                    self.assertEqual((row["previous"], row["proposed"]), ("-", "-"))
                    continue
                self.assertEqual(row["branch"], "main")
                self.assertLessEqual(instant(row["committed"]), instant(row["seen"]))
                self.assertLessEqual(instant(row["seen"]), boundary)
                for field in ("revision", "merge_base"):
                    self.assertRegex(row[field], r"^[0-9a-f]{40}$")
                if row["lock"] == "1":
                    self.assertNotIn("-", (row["previous"], row["proposed"]))
