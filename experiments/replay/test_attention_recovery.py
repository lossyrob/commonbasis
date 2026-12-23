import unittest
from unittest.mock import Mock, call, patch

from attention.recovery import focus, recover


PROJECT = "ac915000-0000-4000-8000-000000000000"


def view(through, revision, claims=None):
    return {
        "project": PROJECT,
        "through": through,
        "pin": f"at:{PROJECT}:{revision}:{through}",
        "revision": revision,
        "claims": claims or {},
        "threads": [],
        "next_cursor": None,
    }


def arrival(event, relation=None):
    return {
        "event": event,
        "project": PROJECT,
        "receipt": f"rcpt-{event}",
        "state": "pending",
        "finding": {"note": f"finding-{event}", "relation": relation},
    }


def publication(event, revision, claim, text, inputs=()):
    return {
        "event": event,
        "revision": revision,
        "change": {"claim": {"id": claim, "text": text}, "inputs": list(inputs)},
    }


def reading(publication, *challenges, carried=False):
    return {
        "last_reviewed": publication["revision"],
        "change": publication["change"],
        "carried_forward": carried,
        "challenges": list(challenges),
    }


def report(receipt, coverage="none", open_challenges=(), evaluations=()):
    return {
        "arrival": receipt,
        "coverage": coverage,
        "open_challenges": list(open_challenges),
        "evaluations": list(evaluations),
    }


def history(*publications):
    return {"project": PROJECT, "revisions": list(publications)}


def inbox(through, cursor, *receipts):
    return {
        "project": PROJECT,
        "through": through,
        "receipts": list(receipts),
        "next_cursor": cursor,
    }


def pending(view, cursor, *reports):
    return {
        "project": PROJECT,
        "through": view["through"],
        "pin": view["pin"],
        "reports": list(reports),
        "next_cursor": cursor,
    }


class RecoverTests(unittest.TestCase):
    @patch("attention.recovery._PAGE_SIZE", "2")
    def test_one_pin_with_later_writes_paging_and_a_reversal(self):
        partial = {
            "receipt": "rcpt-1", "part": "finding-1",
            "disposition": "incorporated", "reason": "Retained the relevant excerpt",
        }
        original = publication(3, 1, "plan", "Keep old method", [partial])
        before = view(3, 1, {"plan": reading(original)})
        change = publication(5, 2, "plan", "Use new method")
        whole = {
            "receipt": "rcpt-4", "disposition": "incorporated", "reason": "Checked another claim",
        }
        other = publication(6, 3, "check", "Second publication in a set", [whole])
        reverse = publication(9, 4, "plan", "Keep old method", [
            {"receipt": "rcpt-8", "disposition": "no_change", "reason": "Reverted plan"}
        ])
        correction = arrival(4, {"corrects": "rcpt-1"})
        new = arrival(7)
        reviewed = arrival(8)
        after = view(9, 4, {
            "plan": reading(reverse, correction),
            "check": reading(other, carried=True),
        })
        old_partial = report(arrival(1), "partial", evaluations=[
            {"claim": "plan", "revision": 1, **partial},
        ])
        old_pending = report(arrival(2))
        open_whole = report(correction, "whole", ["plan"], [
            {"claim": "check", "revision": 3, **whole},
        ])
        new_pending = report(new)
        read = Mock(side_effect=[
            after,
            history(original, change, other, reverse),
            inbox(13, "inbox-page-2", correction, new),
            inbox(13, "inbox-page-3", reviewed, arrival(10)),
            pending(after, "pending-page-2", old_partial, old_pending),
            pending(after, None, open_whole, new_pending),
        ])

        result = recover(read, before)

        self.assertEqual(read.call_args_list, [
            call("view", "--limit", "1"),
            call("history", "--at", after["pin"]),
            call("inbox", "--after", "3", "--limit", "2"),
            call("inbox", "--cursor", "inbox-page-2", "--limit", "2"),
            call("reports", "--pending", "--at", after["pin"], "--limit", "2"),
            call("reports", "--cursor", "pending-page-2", "--limit", "2"),
        ])
        self.assertEqual(result["project"], PROJECT)
        self.assertEqual(result["from_pin"], before["pin"])
        self.assertEqual(result["pin"], after["pin"])
        self.assertEqual(result["events"], [
            {"kind": "arrival", "record": correction},
            {"kind": "publication", "record": change},
            {"kind": "publication", "record": other},
            {"kind": "arrival", "record": new},
            {"kind": "arrival", "record": reviewed},
            {"kind": "publication", "record": reverse},
        ])
        self.assertEqual(result["affected_claims"]["plan"], {
            "before": reading(original),
            "after": reading(reverse, correction),
        })
        self.assertIsNone(result["affected_claims"]["check"]["before"])
        self.assertEqual(result["pending"], [old_partial, old_pending, open_whole, new_pending])

    def test_same_revision_can_gain_a_challenge(self):
        published = publication(2, 1, "plan", "Keep old method")
        before = view(2, 1, {"plan": reading(published)})
        challenge = arrival(3, {"challenges": "rcpt-1"})
        after = view(3, 1, {"plan": reading(published, challenge)})
        unresolved = report(challenge, "none", ["plan"])
        read = Mock(side_effect=[
            after, inbox(3, None, challenge),
            pending(after, None, unresolved),
        ])

        result = recover(read, before)

        self.assertEqual(result["events"], [{"kind": "arrival", "record": challenge}])
        self.assertEqual(result["affected_claims"]["plan"]["after"]["challenges"], [challenge])
        self.assertEqual(result["pending"], [unresolved])

    def test_publish_only_interval_skips_inbox_and_keeps_older_pending(self):
        before = view(1, 0)
        published = publication(2, 1, "new", "Added")
        after = view(2, 1, {"new": reading(published)})
        outstanding = report(arrival(1))
        read = Mock(side_effect=[after, history(published), pending(after, None, outstanding)])

        result = recover(read, before)

        self.assertEqual(result["events"], [{"kind": "publication", "record": published}])
        self.assertEqual(result["pending"], [outstanding])
        self.assertEqual(read.call_count, 3)

    def test_no_events_still_reads_pending(self):
        before = view(1, 0)
        outstanding = report(arrival(1))
        read = Mock(side_effect=[before, pending(before, None, outstanding)])

        result = recover(read, before)

        self.assertEqual(result["events"], [])
        self.assertEqual(result["affected_claims"], {})
        self.assertEqual(result["pending"], [outstanding])

    def test_refuses_interval_with_missing_event(self):
        read = Mock(side_effect=[view(3, 0), inbox(3, None, arrival(2), arrival(3))])

        with self.assertRaisesRegex(ValueError, "missing or duplicate"):
            recover(read, view(0, 0))

    def test_refuses_pending_page_at_a_different_cutoff(self):
        before = view(1, 0)
        read = Mock(side_effect=[before, pending(view(2, 0), None)])

        with self.assertRaisesRegex(ValueError, "pending reports do not match"):
            recover(read, before)

    def test_refuses_repeated_pending_cursor(self):
        before = view(2, 0)
        read = Mock(side_effect=[
            before,
            pending(before, "again", report(arrival(1))),
            pending(before, "again", report(arrival(2))),
        ])

        with self.assertRaisesRegex(ValueError, "cursor repeated"):
            recover(read, before)

    def test_refuses_a_different_project_before_reading_history(self):
        before = view(0, 0)
        foreign = {**before, "project": "another-project", "pin": "at:another-project:0:0"}
        read = Mock(return_value=foreign)

        with self.assertRaisesRegex(ValueError, "not a continuation"):
            recover(read, before)
        read.assert_called_once_with("view", "--limit", "1")


class PickRechecks(unittest.TestCase):
    def example(self):
        correction = arrival(12, {"corrects": "rcpt-1"})
        claims = {
            "proof": reading(publication(2, 1, "proof", "Both versions passed"), correction),
            "contract": reading(publication(4, 2, "contract", "Reopen new output")),
            "switch": reading(publication(6, 3, "switch", "Enable on Monday")),
            "examples": reading(publication(8, 4, "examples", "Publish old files")),
        }
        for name, target, kind in (("contract", "proof", "depends_on"),
                                   ("switch", "contract", "depends_on"),
                                   ("examples", "proof", "mentions")):
            claim = claims[name]["change"]["claim"]
            claim["kind"] = "condition" if name == "contract" else "work"
            claim["links"] = [{"kind": kind, "target": target,
                               "revision": claims[target]["last_reviewed"]}]
        waiting = [report(arrival(i)) for i in range(9, 12)]
        waiting.append(report(correction, "whole", ["proof"]))
        return view(12, 4, claims), waiting

    def test_quiet_shift_includes_the_actual_plan(self):
        saved, waiting = self.example()
        read = Mock(side_effect=[saved, pending(saved, None, *waiting)])
        result = recover(read, saved, budget=1)
        self.assertEqual(result["events"], [])
        self.assertEqual(result["affected_claims"], {})
        self.assertEqual(result["pending"], waiting)
        front = result["focus"]
        self.assertEqual(front["remaining"], 3)
        task, = front["inspect"]
        self.assertEqual(task["claim_id"], "proof")
        self.assertEqual(task["challenges"], ["rcpt-12"])
        self.assertEqual([edge["from"] for edge in task["paths"][0]], ["contract", "switch"])
        self.assertEqual([r["id"] for r in front["statements"]], ["contract", "proof", "switch"])
        self.assertEqual(front["statements"][-1]["text"], "Enable on Monday")

    def test_missing_link_and_budget(self):
        saved, waiting = self.example()
        del saved["claims"]["switch"]["change"]["claim"]["links"]
        front = focus(saved, {}, waiting, 3)
        self.assertEqual(front["inspect"][0]["paths"], [])
        self.assertEqual(front["remaining"], 1)
        self.assertEqual(focus(saved, {}, waiting, 0)["remaining"], 4)
        with self.assertRaises(ValueError):
            recover(None, saved, budget=-1)

    def test_revised_proof_does_not_reopen_an_answered_challenge(self):
        saved, waiting = self.example()
        new = reading(publication(13, 5, "proof", "New reading"))
        new["change"]["claim"]["links"] = [
            {"kind": "depends_on", "target": "contract", "revision": 2}]
        saved = view(13, 5, dict(saved["claims"], proof=new))
        old = {"id": "proof", "text": "Both versions passed"}
        with self.assertRaisesRegex(ValueError, "missing cited version"):
            focus(saved, {"proof"}, waiting[:3], 1)
        front = focus(saved, {"proof"}, waiting[:3], 1, {1: old})
        also = focus(saved, {}, waiting[:3], 1, {1: old})
        self.assertEqual(also, front)
        self.assertEqual(also["earlier"], [{"revision": 1, "claim": old}])
        item, = front["inspect"]
        self.assertFalse(item["challenges"])
        self.assertEqual(len(item["paths"]), 1)
        edge = item["paths"][0][0]
        self.assertEqual((edge["used"], edge["current"]), (1, 5))
        self.assertEqual(front["remaining"], 3)


    def test_challenge_after_plan_and_prerequisite_have_diverged(self):
        proof = publication(2, 1, "proof", "Old reader passed")
        old = publication(4, 2, "contract", "Keep old readers")
        old["change"]["claim"]["links"] = [
            {"kind": "depends_on", "target": "proof", "revision": 1}]
        plan = publication(6, 3, "switch", "Enable on Monday")
        plan["change"]["claim"].update(kind="work", links=[
            {"kind": "depends_on", "target": "contract", "revision": 2}])
        new = publication(8, 4, "contract", "New readers only")
        peer = publication(10, 5, "other", "Enable new readers")
        peer["change"]["claim"].update(kind="decision", links=[
            {"kind": "depends_on", "target": "contract", "revision": 4}])
        claims = {p["change"]["claim"]["id"]: reading(p) for p in (proof, new, plan, peer)}
        before = view(10, 5, claims)
        late = arrival(11, {"corrects": "rcpt-1"})
        now = view(11, 5, dict(claims, proof=reading(proof, late)))
        versions = history(proof, old, plan, new, peer)
        queue = pending(now, None, report(late))
        read = Mock(side_effect=[now, versions, inbox(11, None, late), queue])
        front = recover(read, before)["focus"]
        self.assertEqual(front["earlier"], [{"revision": 2, "claim": old["change"]["claim"]}])
        route, = front["inspect"][0]["paths"]
        self.assertEqual([(e["from"], e["from_revision"]) for e in route],
                         [("contract", 2), ("switch", 3)])
        self.assertNotIn("other", [r["id"] for r in front["statements"]])
        quiet = Mock(side_effect=[now, versions, queue])
        self.assertEqual(recover(quiet, now)["focus"], front)
        # The active plan subsequently moves to the newer prerequisite.
        moved = publication(13, 6, "switch", "Use new readers")
        moved["change"]["claim"].update(kind="work", links=[
            {"kind": "depends_on", "target": "contract", "revision": 4}])
        last = view(13, 6, dict(now["claims"], switch=reading(moved)))
        final = recover(Mock(side_effect=[last, pending(last, None, report(late))]), last)
        self.assertEqual(final["focus"]["inspect"][0]["paths"], [])
        self.assertEqual(final["focus"]["earlier"], [])

    def test_plan_relies_on_proof_of_its_earlier_version(self):
        old = publication(3, 1, "plan", "Check old reader")
        proof = publication(5, 2, "proof", "Run passed")
        proof["change"]["claim"]["links"] = [
            {"kind": "depends_on", "target": "plan", "revision": 1}]
        ready = publication(7, 3, "plan", "Enable after run")
        ready["change"]["claim"].update(kind="work", links=[
            {"kind": "depends_on", "target": "proof", "revision": 2}])
        saved = view(7, 3, {"plan": reading(ready), "proof": reading(proof)})
        read = Mock(side_effect=[saved, history(old, proof, ready),
                                 pending(saved, None, report(arrival(1)))])
        front = recover(read, saved, budget=1)["focus"]
        item, = front["inspect"]
        self.assertEqual(item["claim_id"], "plan")
        route, = item["paths"]
        self.assertEqual([(edge["from"], edge["used"]) for edge in route],
                         [("proof", 1), ("plan", 2)])
        self.assertEqual(front["earlier"], [{"revision": 1, "claim": old["change"]["claim"]}])
        self.assertEqual([row["id"] for row in front["statements"]], ["plan", "proof"])
        self.assertEqual(front["remaining"], 1)

    def test_resolved_dependency_yields_to_pending_report_in_same_interval(self):
        design = publication(2, 1, "design", "Earlier version")
        plan = publication(4, 2, "plan", "Use earlier contract")
        plan["change"]["claim"].update(kind="work", links=[
            {"kind": "depends_on", "target": "design", "revision": 1}])
        before = view(4, 2, {"design": reading(design), "plan": reading(plan)})
        revised = publication(5, 3, "design", "Revised version")
        adopted = publication(6, 4, "plan", "Adopt revised contract")
        adopted["change"]["claim"].update(kind="work", links=[
            {"kind": "depends_on", "target": "design", "revision": 3}])

        for moved in (True, False):
            with self.subTest(moved=moved):
                versions = [design, plan, revised] + ([adopted] if moved else [])
                last = versions[-1]
                new = arrival(last["event"] + 1)
                after = view(new["event"], last["revision"], {
                    "design": reading(revised), "plan": reading(adopted if moved else plan)})
                read = Mock(side_effect=[after, history(*versions), inbox(new["event"], None, new),
                                         pending(after, None, report(new))])
                result = recover(read, before, budget=1)
                self.assertEqual(set(result["affected_claims"]),
                                 {"design", "plan"} if moved else {"design"})
                self.assertEqual(result["pending"], [report(new)])
                front = result["focus"]
                item, = front["inspect"]
                if moved:
                    self.assertEqual(item, {"receipt": new["receipt"]})
                    self.assertEqual(front["remaining"], 2)
                else:
                    self.assertEqual(item["claim_id"], "design")
                    self.assertEqual(front["earlier"][0]["revision"], 1)
                    self.assertEqual(front["remaining"], 1)

if __name__ == "__main__":
    unittest.main()
