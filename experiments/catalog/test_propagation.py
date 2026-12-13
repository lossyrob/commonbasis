"""A small decision replay. Run with python3 -B test_propagation.py."""
import itertools
import unittest

from check import check, load


def replay(*arrivals):
    """Return every inclusion-minimal set of remaining sufficient checks.

    This enumerates successful outcomes for this example's five positive
    checks. It grants no new evidence to the actual snapshot.
    """
    model = load()
    case = next(c for c in model["checks"] if c["id"] == "fleet")
    model["records"]["others"] = {
        "kind": "observation", "scope": dict(model["scopes"]["preview"]),
        "expr": "rest_ok", "source": "Hypothetical coverage of the remaining population"
    }
    candidates = ("run_A", "run_B", "manifest", "inventory", "others")
    base = list(dict.fromkeys(["empty_remainder", "older_B", *arrivals]))

    def evaluate(extra):
        return check(model, dict(case, use=base + list(extra), ask=[]))["status"]

    current = evaluate([])
    if current != "open":
        return current, []
    remaining = [k for k in candidates if k not in base]
    sufficient = []
    for count in range(1, len(remaining) + 1):
        for group in itertools.combinations(remaining, count):
            if any(set(s).issubset(group) for s in sufficient):
                continue
            if evaluate(group) == "entailed":
                sufficient.append(group)
    return current, sufficient


class PropagationTests(unittest.TestCase):
    def test_two_ways_to_settle_one_population_question(self):
        self.assertEqual(replay("run_A", "manifest"), ("open", [
            ("run_B", "inventory"), ("run_B", "others")]))

    def test_status_stays_open_but_remaining_work_changes(self):
        self.assertEqual(replay("run_A", "manifest", "inventory"), ("open", [("run_B",)]))
        self.assertEqual(replay("run_A", "manifest", "run_B"), ("open", [
            ("inventory",), ("others",)]))

    def test_all_arrival_orders_and_retry(self):
        for order in itertools.permutations(("run_A", "manifest", "run_B", "inventory")):
            self.assertEqual(replay(*order, "run_B"), ("entailed", []))

    def test_a_shared_check_is_needed_even_if_inventory_is_complete(self):
        self.assertEqual(replay("run_A", "run_B", "inventory"), ("open", [("manifest",)]))


if __name__ == "__main__":
    for events in [(), ("inventory",), ("run_B",), ("inventory", "run_B")]:
        state, choices = replay("run_A", "manifest", *events)
        condition = " OR ".join(" + ".join(c) for c in choices)
        print(f"{' + '.join(events) or 'initial':20} {state:10} {condition}")
