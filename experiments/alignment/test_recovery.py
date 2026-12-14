"""Crank 7. Synthetic deliveries to one agent. No messages or edits leave this test."""
from collections import Counter
from dataclasses import dataclass
from itertools import product
import unittest


@dataclass(frozen=True)
class Instructions:
    # Version order is supplied by a trusted sender in this experiment.
    version: int
    allow_edit: bool = False
    add_rule: bool = False
    build: str = "r7"


ORIGINAL = Instructions(1)
REVISED = Instructions(2, allow_edit=True)
EXTENDED = Instructions(2, add_rule=True)
POLICIES = ("repeat", "first", "arrival", "revision")


def deliveries(history, resend=None, resend_first=False):
    # Both messages wait behind the startup gate. Priority releases F first.
    queued = [("original", ORIGINAL), ("follow-up", None)]
    yield queued.pop()
    if history:
        yield "history", ORIGINAL
    yield "end of first turn", None
    if resend:
        queued.append(("resend", resend))
    yield from reversed(queued) if resend_first else queued


def execute(events, policy, needs_edit=True):
    active = None
    actions = Counter()
    timeline = {}
    for source, instructions in events:
        if source == "follow-up":
            # A separately requested inspection is safe without the assignment.
            actions["inspect"] += 1
        elif instructions is not None:
            if policy == "first" and active:
                continue
            if policy in ("revision", "scoped") and active:
                if instructions.version == active.version and instructions != active:
                    return actions, active, timeline, "conflict"
                if instructions.version < active.version:
                    continue
            active = instructions
            required = [("review", active.build) if policy == "scoped" else "review"]
            if active.allow_edit and needs_edit:
                required.append("correct")
            if active.add_rule:
                required.append("classify")
            for task in required:
                if policy == "repeat" or not actions[task]:
                    actions[task] += 1
        timeline[source] = actions.copy()
    return actions, active, timeline, "known" if active else "await assignment"


def measure(policy):
    counts = Counter()
    # Expected actions supplied separately from the receiver logic.
    for history, (resend, resend_first, change) in product((False, True), [
            (None, False, None), (ORIGINAL, False, None), (ORIGINAL, True, None),
            (REVISED, False, "correct"), (REVISED, True, "correct"),
            (EXTENDED, False, "classify"), (EXTENDED, True, "classify")]):
        actions, active, timeline, _ = execute(deliveries(history, resend, resend_first), policy)
        expected = {"review", "inspect"}
        if change:
            expected.add(change)
        counts["runs"] += 1
        counts["early review"] += bool(timeline["end of first turn"]["review"])
        counts["duplicate"] += any(n > 1 for n in actions.values())
        counts["miss"] += bool(expected - actions.keys())
        counts["extra"] += bool(actions.keys() - expected)
        counts["stale"] += active != (resend or ORIGINAL)
    return counts


class RecoveryTests(unittest.TestCase):
    def test_history_moves_work_earlier_without_implying_arrival(self):
        for history in (False, True):
            events = list(deliveries(history))
            self.assertEqual(events[0][0], "follow-up")
            self.assertEqual(events[-1][0], "original")
            work, active, _, state = execute(events[:-1], "revision")
            self.assertEqual(work["inspect"], 1)
            self.assertEqual(work["review"], int(history))
            self.assertEqual(active, ORIGINAL if history else None)
            self.assertEqual(state, "known" if history else "await assignment")

    def test_permission_is_neither_required_work_nor_retroactive(self):
        for needed in (False, True):
            work, _, trace, _ = execute(deliveries(False, REVISED), "revision", needed)
            self.assertFalse(trace["original"]["correct"])
            self.assertEqual(work["correct"], int(needed))
            self.assertEqual(work["review"], 1)

    def test_recovered_work_and_additional_rule_survive_delayed_original(self):
        work, active, trace, _ = execute(deliveries(True, EXTENDED, True), "revision")
        self.assertEqual(trace["history"], {"inspect": 1, "review": 1})
        self.assertEqual(work, {"inspect": 1, "review": 1, "classify": 1})
        self.assertEqual(active, EXTENDED)

    def test_same_version_with_conflicting_permissions_stays_unresolved(self):
        work, _, _, state = execute(deliveries(True, Instructions(1, allow_edit=True)), "revision")
        self.assertEqual(state, "conflict")
        self.assertFalse(work["correct"])

    def test_a_revision_can_change_the_meaning_of_work_already_done(self):
        # Hold the task name fixed and change the build to review. The first
        # review cannot satisfy the new request, even under a trusted sequence.
        revised = Instructions(2, build="r8")
        by_name, active, _, _ = execute(deliveries(True, revised, True), "revision")
        self.assertEqual(active, revised)
        self.assertEqual(by_name["review"], 1)  # Only the r7 review took place.
        for build, count in (("r7", 1), ("r8", 2)):
            changes = Instructions(2, build=build)
            work, _, _, _ = execute(deliveries(True, changes, True), "scoped")
            self.assertEqual(work["review", build], 1)
            self.assertEqual(sum(work.values()), 1 + count)  # One inspection.

    def test_outcomes_across_order_and_recovery(self):
        for policy, expected in zip(POLICIES, [(13, 0, 4), (0, 6, 6), (0, 0, 4), (0, 0, 0)]):
            counts = measure(policy)
            self.assertEqual((counts["runs"], counts["early review"], counts["extra"]), (14, 7, 0))
            self.assertEqual((counts["duplicate"], counts["miss"], counts["stale"]), expected, policy)


if __name__ == "__main__":
    for strategy in POLICIES:
        print(strategy, dict(measure(strategy)))
    unittest.main(verbosity=2)
