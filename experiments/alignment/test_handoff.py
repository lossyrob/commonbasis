"""Crank 5. A synthetic startup gate around the existing README router."""
import itertools
import unittest
from dataclasses import dataclass

from replay import assess, route


@dataclass(frozen=True)
class Observation:
    # All three values concern the original kickoff, before any resend.
    owner: str
    delivery: str
    use: str


def trial(gate="forward", receiver="use", owner="A", target="A", resend=False):
    """Queue K1 behind a closed gate. Send the follow-up F after release."""
    released = False
    events = []
    notes = []

    def queue(key):
        notes.append(dict(id=key))
        return key

    def dispatch(key, destination):
        events.append((key, destination, released))

    original = queue("K1")
    if gate == "early":
        dispatch(original, target)  # A closed endpoint drops the attempt in this model.
    released = True
    if gate == "forward":
        dispatch(original, target)
    dispatch(queue("F"), "A")
    if resend:
        dispatch(queue("K2"), "A")

    # Assignment clears the sender's queue even when the endpoint is closed.
    review = [dict(signal=dest if open_ else "closed", receipts=[key])
              for key, dest, open_ in events]
    signals, pending = route(notes, dict(reviews=review, unmatched=[]))
    claims = [dict(id=d, anchor=d, watches=[d]) for d in ("A", "B")]
    deliveries, _ = assess("A B", claims, {}, signals, {})
    inbox = {row["claim"]: row["receipts"] for row in deliveries}
    destination = next((d for d in inbox if "K1" in inbox[d]), None)
    delivery = destination or ("dropped" if "K1" in signals.get("closed", ()) else "pending")
    # Only the harness knows whether a failed attempt was terminal. It also
    # models receiver activity separately from the replay's receipt list.
    use = "closed"  # Completed observation window with no work using K1.
    if destination:
        use = destination if receiver == "use" else receiver
    # A answers F independently of K1. The resend has its own identity.
    replies = {key for key in inbox["A"] if key in ("F", "K2")}
    return Observation(owner, delivery, use), pending, replies


CASES = {
    "lost": dict(gate="early"),
    "still queued": dict(gate="hold"),
    "closed unused": dict(receiver="closed"),
    "still working": dict(receiver="working"),
    "wrong destination": dict(target="B"),
    "reassigned": dict(target="B", owner="B"),
    "complete": {},
}


def compatible(**observed):
    # Omitted fields supply no negative evidence.
    return {name for name, settings in CASES.items()
            if all(getattr(trial(**settings)[0], k) == v for k, v in observed.items())}


class HandoffTests(unittest.TestCase):
    def test_reply_and_empty_queue_can_hide_a_lost_kickoff(self):
        empty = set()
        for name, settings in CASES.items():
            _, pending, replies = trial(**settings)
            self.assertEqual(replies, {"F"}, name)
            if not pending:
                empty.add(name)
        self.assertEqual(empty, set(CASES) - {"still queued"})
        self.assertEqual(trial(gate="early")[0], Observation("A", "dropped", "closed"))
        self.assertEqual(trial()[0], Observation("A", "A", "A"))

    def test_resend_does_not_explain_the_first_attempt(self):
        for name, settings in CASES.items():
            original, _, replies = trial(resend=True, **settings)
            self.assertEqual(replies, {"F", "K2"}, name)
            self.assertEqual(original, trial(**settings)[0], name)

    def test_no_inference_from_an_incomplete_trace(self):
        self.assertEqual(compatible(), set(CASES))
        self.assertEqual(compatible(delivery="A"), {"closed unused", "still working", "complete"})
        self.assertEqual(compatible(use="closed"), {"lost", "still queued", "closed unused"})
        self.assertEqual(compatible(delivery="B", use="B"), {"wrong destination", "reassigned"})
        self.assertEqual(compatible(owner="B", delivery="B", use="B"), {"reassigned"})
        self.assertEqual(compatible(delivery="dropped", use="A"), set())  # contradiction

    def test_which_fields_separate_all_seven_histories(self):
        fields = ("owner", "delivery", "use")
        distinguish = []
        for n in range(len(fields) + 1):
            for subset in itertools.combinations(fields, n):
                outcomes = {tuple(getattr(trial(**args)[0], k) for k in subset)
                            for args in CASES.values()}
                if len(outcomes) == len(CASES):
                    distinguish.append(subset)
        self.assertEqual(distinguish, [fields])


if __name__ == "__main__":
    unittest.main(verbosity=2)
