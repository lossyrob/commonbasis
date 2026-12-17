"""Offline checks for the dated note study. The real archive stays local."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from kafka import maintenance as study, reader

EARLY, LATE = study.EVENTS["251"]
SIDE = "0000000001"
ROWS = [("01", "a", EARLY, "[DISCUSS] KIP-251 Timestamp", "First"),
        ("02", "b", SIDE, "[DISCUSS] KIP-228 Timestamp", "Second"),
        ("03", "c", LATE, "[DISCUSS] KIP-251 Timestamp", "Third\nOn Monday\n> First"),
        ("04", "d", "0000000002", "Timestamp", "Future")]
NOTES = {"draft": "Previous idea", "refresh": "Changed idea"}


class Maintenance(unittest.TestCase):
    def test_two_cutoffs_and_one_common_handoff(self):
        views = {s: study.build(ROWS, "251", s, NOTES) for s in study.STAGES}
        self.assertEqual(list(views["draft"]["messages"]), [EARLY])
        for s in study.STAGES[1:]:
            self.assertEqual(list(views[s]["messages"]), [EARLY, SIDE, LATE])
        self.assertEqual(len({views[s]["task"] for s in study.STAGES[2:]}), 1)
        for stage, view in views.items():
            start = reader.answer(view, ["start"])
            self.assertEqual(NOTES["draft"] in start, stage in ("prior", "refresh"))
            self.assertEqual(NOTES["refresh"] in start, stage == "current")
            self.assertEqual(SIDE in start, stage == "refresh")
            self.assertNotIn("Third", start)
            self.assertNotIn("Future", json.dumps(view))
            self.assertEqual(reader.answer(view, ["find", "idea"]), "No match.")
        for incomplete in (ROWS[1:], ROWS[:2], ROWS[::-1]):
            with self.assertRaises(ValueError):
                study.build(incomplete, "251", "refresh", NOTES)

    def test_extra_matches_are_outside_numbered_discussion_and_within_window(self):
        extra = study.neighbors(ROWS, "251", "Second")
        self.assertEqual(set(extra), {SIDE})
        self.assertEqual(extra[SIDE]["title", "title"], {"timestamp"})
        self.assertEqual(extra[SIDE]["note", "title"], set())
        self.assertEqual(extra[SIDE]["note", "full"], {"second"})
        linked = ROWS.copy()
        linked[1] = (*ROWS[1][:4], "Second, see KIP 251")
        self.assertEqual(study.neighbors(linked, "251", "Second"), {})

    def test_replay_requires_direct_reads_and_the_full_lead(self):
        view = study.build(ROWS, "251", "current", NOTES)
        data = json.dumps(view, ensure_ascii=False).encode()
        item = dict(view_sha256=sha256(data).hexdigest(), proposal="251", stage="current",
                    answer=LATE, trace=[], id="fixture")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "view.json").write_bytes(data)
            for args in (["start"], ["read", LATE + ":0:2"], ["read", LATE]):
                item["trace"].append(dict(args=args, bytes=len(reader.run(root, args))))
        self.assertEqual(study.replay(view, item)[1], 3)
        with self.assertRaisesRegex(ValueError, "Citation"):
            study.replay(view, dict(item, answer=SIDE))
        with self.assertRaisesRegex(ValueError, "complete update"):
            study.replay(view, dict(item, trace=item["trace"][:2]))
        with self.assertRaisesRegex(ValueError, "inputs"):
            study.replay(dict(view, task="Different"), item)
        item["trace"][0]["bytes"] += 1
        with self.assertRaisesRegex(ValueError, "length"):
            study.replay(view, item)

    def test_saved_scores_and_costs(self):
        readings = study.receipts()
        self.assertEqual(len({r["id"] for r in readings.values()}), 15)
        for stage, calls, size in [("draft", 18, 65198), ("refresh", 11, 73459),
                                   ("search", 24, 79054), ("prior", 21, 89541),
                                   ("current", 22, 102710)]:
            group = [readings[n, stage] for n in study.EVENTS]
            self.assertEqual(sum(len(r["trace"]) for r in group), calls)
            self.assertEqual(sum(c["bytes"] for r in group for c in r["trace"]), size)
            for r in group:
                self.assertLessEqual(len(r["answer"].split()), 160)
                self.assertLessEqual(len(r["trace"]), reader.CALLS)
                self.assertLessEqual(sum(c["bytes"] for c in r["trace"]), reader.LIMIT)
                if stage == "draft":
                    self.assertEqual(r["scores"], [])
                elif stage == "refresh":
                    self.assertEqual(len(r["scores"]), 2)
                    for score in r["scores"]:
                        self.assertRegex(score, r"^11[01]00$")
                else:
                    self.assertEqual(r["scores"], ["11100", "11100"])
        disagreements = [r["id"] for r in readings.values() if len(set(r["scores"])) > 1]
        self.assertEqual(disagreements, ["0EFB"])
