"""Crank 9. Compare work plans on synthetic r8 inputs to the catalog pair check."""
from dataclasses import dataclass, replace
from itertools import product
import unittest

from impact import check, load


@dataclass(frozen=True)
class Request:
    build: str = "r8"
    artifact: str = "digest-1"
    approval: str = "policy-1"
    snapshot: str = "s1"


OLD = Request(build="r7")
NEW = Request()
TASKS = ("manifest", "run_A", "run_B")


def plan(strategy, target, b_log):
    """All original checks passed. The original B receipt lacks a build."""
    if strategy == "repeat":
        return {key: "run" for key in TASKS}
    if strategy == "name":
        return {key: "reuse" for key in TASKS}
    if strategy != "selective":
        raise ValueError(strategy)
    # Investigator-supplied assumptions. Manifest approval concerns the bytes
    # and policy. Server observations also depend on build and activation.
    same_manifest = (OLD.artifact, OLD.approval) == (target.artifact, target.approval)
    return {
        "manifest": "reuse" if same_manifest else "run",
        "run_A": "reuse" if OLD == target else "run",
        "run_B": "reuse" if b_log is not None and b_log == target else "run",
    }


def verdict(facts):
    """Present only the strategy's asserted r8 premises to the unchanged checker."""
    model = load()
    case = next(c for c in model["checks"] if c["id"] == "pair")
    target = dict(model["scopes"]["preview"], build="r8")
    model["scopes"]["preview"] = target
    for key, passed in facts.items():
        record = model["records"][key]
        record["scope"] = target.copy()
        record["source"] = "Synthetic r8 assertion from " + key
        if not passed:
            record["expr"] = "not " + record["expr"]
    return check(model, dict(case, use=list(facts)))["status"]


# Expected work given the available records, fixed independently of the strategy.
CASES = (
    ("linked to r8", NEW, {"run_A"}),
    ("linked to r7", OLD, {"run_A", "run_B"}),
    ("no mapping", None, {"run_A", "run_B"}),
)


def compare(strategy):
    runs = missed = repeats = lookups = 0
    for _, log, needed in CASES:
        work = plan(strategy, NEW, log)
        actual = {key for key, action in work.items() if action == "run"}
        runs += len(actual)
        missed += len(needed - actual)
        repeats += len(actual - needed)
        lookups += int(strategy == "selective")
    return runs, missed, repeats, lookups


def restricted_run(correction, permissions=()):
    """Events in effective order. Each authorized rerun here succeeds."""
    planned = plan("selective", NEW, None)
    allowed = {("reviewer", k, NEW.build) for k in TASKS}
    facts = {k: True for k in TASKS if planned[k] == "reuse"}
    performed = []

    def execute(key):
        if key not in facts and ("reviewer", key, NEW.build) in allowed:
            performed.append(key)
            facts[key] = True

    execute("run_A")
    allowed.remove(("reviewer", "run_B", NEW.build))
    execute("run_B")
    before = verdict(facts)
    # A later correction identifies a prior run. It has no authority to
    # grant a new action. Only explicit grants can change permissions.
    updated = plan("selective", NEW, correction)
    if updated["run_B"] == "reuse":
        facts["run_B"] = True
    allowed.update(permissions)
    execute("run_B")
    return before, performed, verdict(facts)


class ReuseTests(unittest.TestCase):
    def test_cost_against_the_three_expected_work_sets(self):
        self.assertEqual(compare("repeat"), (9, 0, 4, 0))
        self.assertEqual(compare("selective"), (5, 0, 0, 3))
        self.assertEqual(compare("name"), (0, 5, 0, 0))

    def test_check_the_verdict_even_when_a_new_run_fails(self):
        false_clearances = dict.fromkeys(("repeat", "selective", "name"), 0)
        worlds = 0
        for name, log, _ in CASES:
            # A linked r8 pass already establishes B. Otherwise either outcome
            # is possible on r8. The test's truth table never comes from plan().
            for a, b in product((True, False), (True,) if log == NEW else (True, False)):
                worlds += 1
                target = {"manifest": True, "run_A": a, "run_B": b}
                expected = "entailed" if a and b else "ruled out"
                for strategy in false_clearances:
                    work = plan(strategy, NEW, log)
                    facts = {k: target[k] if work[k] == "run" else True for k in TASKS}
                    with self.subTest(case=name, a=a, b=b, strategy=strategy):
                        result = verdict(facts)
                        self.assertEqual(result, "entailed" if strategy == "name" else expected)
                        if result == "entailed" and expected == "ruled out":
                            false_clearances[strategy] += 1
        self.assertEqual(worlds, 10)
        self.assertEqual(false_clearances, {"repeat": 0, "selective": 0, "name": 7})

    def test_reuse_needs_a_reason_and_can_expire(self):
        for changed in (replace(NEW, artifact="digest-2"), replace(NEW, approval="policy-2")):
            self.assertEqual(plan("selective", changed, NEW)["manifest"], "run")
        self.assertEqual(plan("selective", NEW, replace(NEW, snapshot="s0"))["run_B"], "run")
        self.assertEqual(plan("selective", OLD, OLD), dict.fromkeys(TASKS, "reuse"))

    def test_a_correction_can_settle_the_claim_without_permitting_a_rerun(self):
        unrelated = [("other", "run_B", "r8"), ("reviewer", "run_A", "r8"),
                     ("reviewer", "run_B", "r7")]
        self.assertEqual(restricted_run(NEW, unrelated), ("open", ["run_A"], "entailed"))
        for evidence in (OLD, None):
            self.assertEqual(restricted_run(evidence, unrelated), ("open", ["run_A"], "open"))
        grant = [("reviewer", "run_B", "r8")]
        self.assertEqual(restricted_run(OLD, grant), ("open", ["run_A", "run_B"], "entailed"))
        self.assertEqual(restricted_run(NEW, grant), ("open", ["run_A"], "entailed"))


if __name__ == "__main__":
    for method in ("repeat", "selective", "name"):
        print(method, "runs, missed, repeats, log checks:", *compare(method))
    unittest.main(verbosity=2)
