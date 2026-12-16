"""Reader controls and a separate post-trial check of scoped replacement."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from kafka import prepare, reader
from view import select


class StudyInputs(unittest.TestCase):
    def test_report_matches_all_nine_saved_readings(self):
        lines = (prepare.HERE / "runs.jsonl").read_text(encoding="utf8").splitlines()
        self.assertEqual(len(lines), 9)
        runs = [json.loads(line) for line in lines]
        for arm, findings, size in [("search", 6, 110243), ("index", 7, 107934),
                                    ("notes", 8, 102836)]:
            group = [r for r in runs if r["condition"] == arm]
            self.assertEqual({r["proposal"] for r in group}, set(prepare.CASES))
            self.assertEqual(sum(r["agreed_scores"][:3].count("1") for r in group), findings)
            total = 0
            for row in group:
                self.assertRegex(row["agreed_scores"], r"^[01]{3}11100$")
                self.assertLessEqual(len(row["answer"].split()), 250)
                self.assertEqual(len(row["trace"]), reader.CALLS)
                used = sum(call["bytes"] for call in row["trace"])
                self.assertLessEqual(used, reader.LIMIT)
                total += used
            self.assertEqual(total, size)

    def test_filter_entire_prior_discussion_and_count_each_opening_once(self):
        rows = []
        for n, last in [(1, "permissions"), (2, "ordinary"), (3, "ordinary")]:
            for j in range(5):
                rows.append(("2017", str(j), str(j), f"Re: [DISCUSS] KIP {n}", last))
            for _ in range(2):
                rows.append(("2018", "a", "b", f"[VOTE] KIP-{n}", "open"))
        self.assertEqual(list(prepare.choose(rows)), [("2", 12), ("3", 19)])

    def test_same_sources_no_post_cutoff_text_or_index_entries(self):
        rows = [("2017", "a", "0123456789", "[DISCUSS] KIP 229", "earlier"),
                ("2018", "b", prepare.CASES["229"], "[VOTE] KIP-229", "proposal"),
                ("2019", "c", "9876543210", "KIP 999", "outcome")]
        views = prepare.build(rows, "229", 1, "reading [0123456789]")
        self.assertEqual(views, prepare.build(rows[:2], "229", 1, "reading [0123456789]"))
        self.assertEqual(views["search"]["messages"], views["notes"]["messages"])
        self.assertEqual(len(views["index"]["index"]["229"]), 2)
        self.assertNotIn("note", views["index"])
        self.assertNotIn("index", views["search"])
        with self.assertRaises(ValueError):
            prepare.build(rows, "229", 1, "later [9876543210]")

    def test_limit_by_returned_bytes_and_calls(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "view.json").write_text(json.dumps({"messages": {"a": "é" * 20000}}))
            outputs = [reader.run(p, ["read", "a:0:19000"]) for _ in range(9)]
            self.assertLessEqual(sum(map(len, outputs)), reader.LIMIT)
            self.assertTrue(all(b"\xef\xbf\xbd" not in output for output in outputs))
            self.assertFalse(outputs[5])
            (p / "trace.jsonl").write_text("")
            for _ in range(8):
                self.assertTrue(reader.run(p, ["read", "a:0:2"]))
            self.assertFalse(reader.run(p, ["read", "a:0:2"]))


# Two real KIP-145 messages and an investigator's later interpretation.
# Vary only the reference scheme. The worker study never received these labels.
FIRST = "2018-01-17T16:57:39Z"
LAST = "2018-01-17T23:42:55Z"
ANNOTATED = "2026-12-16T23:48:22Z"


def snapshot(grouping, at, withhold=()):
    rows = []
    for key, topic, message, time, reading in [
        ("added", "rawValue", "18aa584f32", FIRST, "proposed"),
        ("type", "SchemaAndValue", "18aa584f32", FIRST, "removed from Header"),
        ("withdrawn", "rawValue", "26824ef8af", LAST, "withdrawn"),
    ]:
        ref = {"message": message, "proposal": "KIP-145", "point": topic}[grouping]
        # For message and proposal scope the first message supplies both readings.
        source = "source-" + ("added" if key == "type" and grouping != "point" else key)
        if not any(row["id"] == source for row in rows):
            rows.append(dict(kind="source", id=source, ref=ref, revision=message,
                             text=message, by="Kafka dev", effective_at=time,
                             available_at=time, recorded_at=None))
        rows.append(dict(kind="assertion", id=key, by="investigator", subject=topic,
                         relation="current proposal", object=reading, scope=["KIP-145"],
                         origin="post-trial reading", basis=[source], effective_at=time,
                         available_at=ANNOTATED, recorded_at=ANNOTATED))
    visible = select(rows, "annotated", at, annotations_at=ANNOTATED, withhold=withhold)
    return {r["id"] for r in visible if r["kind"] == "assertion"}


class Replacement(unittest.TestCase):
    def test_same_initial_answer_different_later_failure_modes(self):
        for grouping in ("message", "proposal", "point"):
            self.assertEqual(snapshot(grouping, FIRST), {"added", "type"})
        self.assertEqual(snapshot("message", LAST), {"added", "type", "withdrawn"})
        self.assertEqual(snapshot("proposal", LAST), {"withdrawn"})
        self.assertEqual(snapshot("point", LAST), {"type", "withdrawn"})
        self.assertEqual(snapshot("point", LAST, ["source-withdrawn"]), {"type"})
