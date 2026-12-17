"""Check the frozen handoff and replay logic without downloading any mail."""
from hashlib import sha256
from unittest import TestCase

from shutdown import audit, study
from status.audit import replay


class ShutdownTest(TestCase):
    def test_frozen_inputs_and_saved_cohort(self):
        normalized = (study.HERE / "study.py").read_text(encoding="utf-8").encode()
        self.assertEqual(sha256(normalized).hexdigest(),
                         "6a1f0e76bc7d95f66773ea36fbb913b068ce30bf5f506c62a34ca2091673e204")
        rows = audit.cohort()
        self.assertEqual(len(rows), 8)
        for row in rows:
            links, question, challenge = study.CELLS[row["cell"]]
            data = study.view({}, links, question)
            self.assertEqual(data["messages"], study.fixture())
            self.assertEqual("F17 references" in data["entry"], links)
            self.assertEqual(study.QUESTION in data["entry"], question)
            self.assertEqual(data, study.view({}, links, question, cosmetic=False))
            self.assertEqual(row["view"], rows[row["cell"] ^ 1]["view"])

    def test_title_and_cosmetic_edit_do_not_expose_a_changed_result(self):
        data = study.view({}, True, False)
        _, ledger, aspen, birch, cedar, edit = data["messages"]
        commands = [["start"], ["read", ledger, edit], ["find", "Runner detail"],
                    ["read", birch], ["read", aspen, cedar]]
        trace = [dict(args=args, bytes=len(out))
                 for args, (out, _) in zip(commands, replay(data, commands))]
        a = dict(id="before", text=f"{ledger} {birch}", actions="UUU", gate="inspect")
        row = dict(cell=4, trace=trace, split=3, answers=[a, a], view=study.digest(data))
        before, after = audit.measure(row, {})
        self.assertEqual(before["full"], [False] * 3)
        self.assertEqual(before["cited"], [False, True, False])
        self.assertEqual(before["cosmetic"], 2)
        self.assertEqual(before["flip"], [None] * 3)
        self.assertEqual(after["flip"], [5, 4, 5])
        self.assertEqual(after["full"], [True] * 3)
        trace[2]["bytes"] += 1
        with self.assertRaisesRegex(ValueError, "delivery sizes"):
            list(audit.measure(row, {}))
