"""Crank 9. Can an unchanged README draft tell us what needs fixing?"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import replay


HERE = replay.HERE
DECISION = "combinations"
EXPECTED = replay.read_json("edits.json")[DECISION]["receipts"]
REVIEWED = replay.by_id(replay.read_rows(HERE / "contributions.ndjson"))["c05"]
REVERSAL = "The checker identified the candidates without me supplying any list."


def trial(disconnect=False, replacement=None):
    """Vary only the destination and the incoming body in a disposable copy."""
    routing = replay.read_json("routing.json")
    if disconnect:
        route = next(r for r in routing["reviews"] if r["receipts"] == ["c05"])
        route["signal"] = "catalog.disconnected"
    notes = replay.read_rows(HERE / "contributions.ndjson")
    current = replay.by_id(notes)["c05"]
    if replacement is not None:
        current["note"] = replacement

    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("claims.json", "edits.json"):
            (folder / name).write_bytes((HERE / name).read_bytes())
        (folder / "routing.json").write_text(json.dumps(routing), encoding="utf-8")
        (folder / "contributions.ndjson").write_text(
            "".join(json.dumps(row) + "\n" for row in notes), encoding="utf-8")
        with patch.object(replay, "HERE", folder):
            report, draft = replay.run(
                (replay.ROOT / "README.md").read_text(encoding="utf-8"),
                replay.read_rows(HERE / "arrivals.ndjson"))
    row = next(r for r in report["passages"] if r["claim"] == DECISION)
    return report, draft, row, current


def compare(row, current, reviewed):
    """The historical record comes from the experiment, outside replay."""
    reached = None if row is None else row["receipts"] == EXPECTED
    same = None if reviewed is None or current is None else current == reviewed
    return reached, same


class ReconsiderTests(unittest.TestCase):
    def test_same_visible_outcome_for_four_histories(self):
        baseline, _, _, _ = trial()
        expected_patch = (HERE / "proposed.patch").read_text(encoding="utf-8")
        self.assertTrue(expected_patch.strip())
        self.assertEqual(EXPECTED, ["c05"])
        histories = set()
        for missing in (False, True):
            for changed in (False, True):
                with self.subTest(missing=missing, changed=changed):
                    report, draft, row, current = trial(missing, REVERSAL if changed else None)
                    self.assertEqual(draft, expected_patch)
                    self.assertEqual(report["untriaged"], [])
                    self.assertEqual(report["comparisons"], baseline["comparisons"])
                    if not missing:
                        self.assertEqual(report, baseline)
                    self.assertEqual(row["state"], "unchanged" if missing else "retain")
                    signals = compare(row, current, REVIEWED)
                    self.assertEqual(signals, (not missing, not changed))
                    histories.add(signals)
        self.assertEqual(len(histories), 4)
        for i in (0, 1):
            self.assertEqual(len({h[i] for h in histories}), 2)

    def test_absent_history_leaves_a_question_open(self):
        _, _, row, current = trial()
        self.assertEqual(compare(None, current, REVIEWED), (None, True))
        self.assertEqual(compare(row, current, None), (True, None))
        self.assertEqual(compare(row, None, REVIEWED), (True, None))

    def test_version_difference_cannot_establish_a_reversal(self):
        baseline, _, _, _ = trial()
        for rewrite in (REVIEWED["note"] + " ", REVERSAL):
            report, _, row, current = trial(replacement=rewrite)
            self.assertEqual(report, baseline)
            self.assertEqual(compare(row, current, REVIEWED), (True, False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
