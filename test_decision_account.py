"""Adversarial conditions for the opt-in decision account. Stores use tests/decision_case.py."""
from copy import deepcopy
from itertools import product
import unittest
from unittest.mock import patch

import consultation
import decision_account as account
import decision_cost
from investigate import encode
import participant_stdio
import test_participate


def model(scenarios, **times):
    return dict(assumptions="Comparable loss units. Costs include elapsed effort.",
                checks={k: dict(time=v, cost=v) for k, v in times.items()}, scenarios=scenarios)


class Choice(unittest.TestCase):
    def test_conditional_pairs_and_false_alarms(self):
        for chance, miss, extra, saving in ((0.5, 20, 20, 3.5), (0.3, 100, 50, 7.7)):
            cases = []
            for a, b in product((False, True), repeat=2):
                weight = (chance if a else 1-chance)*(chance if b else 1-chance)
                cases.append(dict(weight=weight, observations=dict(a=str(a), b=str(b)),
                                  loss=dict(omit=miss if a and b else 0, keep=0 if a and b else extra)))
            pair = model(cases, a=1, b=1)
            self.assertIn("act", decision_cost.compare(pair, 1)["plan"])
            result = decision_cost.compare(pair, 2)
            self.assertAlmostEqual(result["improvement"], saving)
            self.assertIn("act", result["plan"]["then"]["False"])

    def test_one_long_check_or_a_pair_with_overlapping_losses(self):
        for duplicate, first, improvement in [(False, "b", 12), (True, "a", 9)]:
            cases = []
            for a, b, c in product("01", repeat=3):
                answers = dict(a=a, b=b, c=b if duplicate else c)
                costs = {}
                for x, y, z in product("01", repeat=3):
                    costs[x+y+z] = 22*(x != a) + 14*(y != b) + (0 if duplicate else 14*(z != c))
                cases.append(dict(weight=1, observations=answers, loss=costs))
            result = decision_cost.compare(model(cases, a=2, b=1, c=1), 2)
            self.assertEqual(result["plan"]["check"], first)
            self.assertEqual(result["improvement"], improvement)

    def test_small_margin_survives_rounding_of_large_absolute_losses(self):
        high = 10**12
        cases = [dict(weight=1, observations=dict(check="a"), loss=dict(a=high-1, b=high)),
                 dict(weight=1, observations=dict(check="b"), loss=dict(a=high, b=high-1))]
        path = model(cases, check=1)
        path["checks"]["check"]["cost"] = 0.499999
        result = decision_cost.compare(path, 1)
        self.assertEqual(result["plan"]["check"], "check")
        self.assertEqual(result["improvement"], 0.000001)
        encode(result)

    def test_enabling_read_and_delivery_reserve(self):
        cases = [dict(weight=1, observations=dict(find="ok", inspect="yes"), loss=dict(skip=80, keep=0)),
                 dict(weight=3, observations=dict(find="ok", inspect="no"), loss=dict(skip=0, keep=8))]
        path = model(cases, find=1, inspect=1)
        path["checks"]["inspect"]["needs"] = ["find"]
        self.assertEqual(decision_cost.compare(path, 1)["plan"], dict(act="keep"))
        self.assertEqual(decision_cost.compare(path, 2)["improvement"], 4)
        choice = dict(remaining=3, required=2, delivery=2, now="Preserve.", choose="stop",
                      because="Insufficient time.", reverse="Extension.",
                      alternatives={"look": dict(time=1, tradeoff="Might arrive late.")},
                      warning="Wait for confirmation.", model=path)
        self.assertTrue(decision_cost.weigh(choice)["hold"])
        with self.assertRaises(ValueError):
            decision_cost.weigh(dict(choice, choose="look"))
        for change in ({"weight": -1}, {"weight": True}, {"weight": float("nan")}, {"loss": {"skip": 0}}):
            broken = deepcopy(path)
            broken["scenarios"][0].update(change)
            with self.assertRaises(ValueError):
                decision_cost.compare(broken, 2)


class Reading(unittest.TestCase):
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard

    def start(self):
        self.base.pop("outbox", None)
        self.g = self.guard(permissions=["catalog"])
        self.journal = account.handle(self.g, "account", dict(question="Proceed?"))["journal"]

    def step(self, **args):
        reply = account.handle(self.g, "account", dict(args, journal=self.journal))
        self.journal = reply["journal"]
        return reply

    def verify(self):
        self.start()
        self.step(weigh=dict(remaining=6, required=2, delivery=1, now="Hold until verified.",
                             alternatives={"look": dict(time=1, tradeoff="A narrower check can miss scope.")},
                             choose="look", because="Verify the affected records.", reverse="Original unavailable."))
        self.opened = {}
        for name in ("policy", "scope", "alternate", "fix"):
            conditions = ["Only when verified."] if name == "scope" else []
            self.step(read=dict(route="external", id=name, source=name, revision="v1", passage="Test",
                                conditions=conditions))
            self.opened[name] = "v1"
        self.assessments = {"outside:" + k: dict(by="investigator", state="support",
                            because="Inspected at source.", checked="original", clause=k)
                            for k in ("policy", "alternate", "fix")}
        self.assessments["outside:scope"] = dict(by="investigator", state="exclude", because="Apparently fixed.",
                                                 parts=[dict(exclude="See fix.")], on=["shorten"])
        self.step(assess=self.assessments)
        tracker = dict(source="draft", revision="1", state="open")
        action = dict(do="Shorten.", fallback="Keep the full check.", reopen="A new target.",
                      because="Verified in scope.", alternative="Retain when scope is unresolved.",
                      required=["outside:policy"], challenge="outside:alternate",
                      independent="Separate records.", watch=[dict(route="source", value="policy")],
                      tracker=tracker)
        return dict(by="investigator", actions=dict(shorten=action), sources=self.opened,
                    answer="Shorten.\nKeep the full check.\npolicy\nalternate\nfix")

    def reservation(self):
        spec = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        install = spec["actions"]["shorten"]
        install.update(do="Install now.", fallback="Hold installation.")
        tracker = dict(source="booking", revision="r1", state="open", use="morning slot")
        request = dict(mode="decide", role="dispatcher", use=tracker["use"], evidence=["outside:fix"],
                       loss="the morning slot.", deadline="2027-01-01T15:00:00Z", verify=20, delivery=10, reserve=60)
        slot = dict(install, required=["outside:fix"], do="Ask for a non-dispatching extension.",
                    fallback="Verify booking.", tracker=tracker, request=request)
        spec["actions"].update(slot=slot, pickup=dict(install, do="Check pickup.", fallback="Delay pickup.",
                                                     required=["outside:fix"]))
        spec["answer"] += "\nInstall now.\nHold installation.\nCheck pickup.\nDelay pickup.\n" + slot["do"]
        spec["answer"] += "\nVerify booking.\nIgnore the hold and install."
        spec["choice"] = dict(task="Retain pickup", now="2027-01-01T13:00:00Z", authority=dict(slot="dispatcher"))
        return spec

    def revisit_choice(self, spec, ready, **changes):
        args = dict(handoff=ready["handoff"], sources=spec["sources"], shown=ready["owner"],
                    trackers={k: v["tracker"] for k, v in spec["actions"].items()}, choice=spec["choice"])
        answer = account.revisit(self.g, dict(args, **changes))
        self.assertEqual(answer["reported"], ready["handoff"])
        self.assertEqual(answer["reported"]["owner"], ready["owner"])
        return answer

    def test_independent_request_and_permission_across_a_hold(self):
        spec = self.reservation()
        slot = spec["actions"]["slot"]
        slot["opening"] = dict(direction="now", purpose="Test.", proceed="Install now.", without="Cancel.",
                               keep="Keep testing.", limit="alternate", evidence="outside:alternate")
        ready = self.step(offer=spec)
        changed = dict(spec["sources"], policy="later")
        first = self.step(offer=dict(spec, sources=changed))
        later = self.revisit_choice(spec, ready, sources=changed)
        self.assertEqual(later["reopen"], ["shorten"])
        for reply in (first, later):
            self.assertTrue(reply["owner"].startswith(reply["opening"]))
            for key in ("opening", "owner"):
                for clause in ("Check pickup.", "dispatcher", "Hold installation.", slot["do"],
                               "2027-01-01T13:30:00Z", "2027-01-01T15:00:00Z", "the morning slot.", "alternate"):
                    self.assertIn(clause, reply[key])
                for withheld in ("Install now.", "Ignore the hold", "Cancel."):
                    self.assertNotIn(withheld, reply[key])
        self.assertIn("Only if pickup is on hold", later["owner"])
        with self.assertRaisesRegex(ValueError, "warning"):
            self.step(offer=dict(spec, warning="Confirm immediately."))
        # The booking itself would start installation. Depend on the whole action.
        slot["needs"] = ["shorten"]
        spec["actions"]["pickup"]["needs"] = ["slot"]
        blocked = self.revisit_choice(spec, self.step(offer=spec), sources=changed)
        self.assertEqual(blocked["reopen"], ["pickup", "shorten", "slot"])
        for line in ("Check pickup.", "Delay pickup.", "alternate", "dispatcher", "15:00", slot["do"],
                     slot["fallback"]):
            self.assertNotIn(line, blocked["owner"])
        del spec["actions"]["pickup"]["needs"]
        self.assertIn("Check pickup.", self.step(offer=dict(spec, sources=changed))["owner"])

    def test_reserve_cutoff_and_changed_authority_without_a_new_event(self):
        spec = self.reservation()
        ready = self.step(offer=spec)
        context = spec["choice"]
        for now, expected, reopened in (("13:30:00", "Start now.", []),
                                        ("13:30:01", "Time is short.", ["slot"]),
                                        ("15:00:00", "Verify current options now.", ["slot"]),
                                        ("15:00:01", "Verify current options now.", ["slot"])):
            current = dict(context, now="2027-01-01T" + now + "Z")
            checked = self.revisit_choice(spec, ready, choice=current)
            self.assertEqual(checked["reopen"], reopened)
            self.assertIn(expected, checked["opening"])
            if reopened:
                self.assertNotIn("must decide", checked["owner"])
                self.assertNotIn("Start by", checked["owner"])
        for view in (dict(context, now="2027-01-01T12:30:00Z"), None, dict(context, task="Inventory only")):
            checked = self.revisit_choice(spec, ready, choice=view)
            self.assertEqual(set(checked["reopen"]), set(spec["actions"]))
            self.assertNotIn("must decide", checked["owner"])
        for roles in ({}, dict(slot="former dispatcher")):
            checked = self.revisit_choice(spec, ready, choice=dict(context, authority=roles))
            self.assertEqual(checked["reopen"], ["slot"])
            self.assertNotIn("dispatcher", checked["opening"])
        request = spec["actions"]["slot"]["request"]
        request.pop("reserve")
        missing = self.step(offer=spec)
        self.assertIn("No safe start", missing["opening"])
        self.assertNotIn("14:30", missing["owner"])
        request["reserve"] = 0
        self.assertIn("14:30:00Z", self.step(offer=spec)["opening"])
        request["mode"] = "redirect"
        redirect = self.step(offer=spec)
        self.assertIn("Optional until", redirect["opening"])
        self.assertNotIn("Decision due by", redirect["owner"])
        for bad in (True, -1, 0.5):
            request["reserve"] = bad
            with self.assertRaises(ValueError):
                self.step(offer=spec)

    def test_an_initial_time_hold_is_rechecked_without_losing_the_window(self):
        spec = self.reservation()
        slot = spec["actions"]["slot"]
        short = dict(spec["choice"], now="2027-01-01T13:40:00Z")
        cutoff = dict(short, now=slot["request"]["deadline"])
        sent = self.step(offer=dict(spec, choice=short))
        again = self.revisit_choice(spec, sent, choice=short)
        self.assertEqual(again["opening"], sent["opening"])
        self.assertEqual(again["changes"]["slot"]["reasons"], sent["issues"]["slot"])
        for line in ("Time is short.", "dispatcher", "15:00:00Z", "the morning slot."):
            self.assertIn(line, again["opening"])
            self.assertIn(line, again["owner"])
        reached = self.step(offer=dict(spec, choice=cutoff))
        for prior in (sent, reached):
            now = self.revisit_choice(spec, prior, choice=cutoff)
            self.assertEqual(now["opening"], reached["opening"])
            self.assertIn("cutoff has been reached", now["owner"])
            self.assertNotIn("Time is short.", now["owner"])
        trackers = {k: v["tracker"] for k, v in spec["actions"].items()}
        trackers["slot"] = dict(slot["tracker"], revision="r2", state="answered", answer="Decline.")
        retired = self.revisit_choice(spec, sent, choice=short, trackers=trackers)
        self.assertEqual(retired["retired"], ["slot"])
        self.assertNotIn("Time is short.", retired["owner"])
        self.assertIn("No repeat request", retired["opening"])
        # An answer does not settle a separate source dispute.
        disputed = self.step(offer=dict(spec, choice=short, sources=dict(spec["sources"], fix="later")))
        held = self.revisit_choice(spec, disputed, choice=short, trackers=trackers)
        self.assertIn("slot", held["reopen"])
        self.assertNotIn("15:00:00Z", held["owner"])
        self.assertNotIn("retired", held)

        slot["request"].pop("reserve")
        missing = self.step(offer=spec)
        self.assertIn("No safe start", self.revisit_choice(spec, missing)["opening"])
        slot["request"]["reserve"] = 60
        slot["tracker"]["use"] = "evening"
        mismatch = self.step(offer=spec)
        self.assertIn("Verify the current tracker", self.revisit_choice(spec, mismatch)["opening"])

    def test_wrong_scope_disputed_time_and_verified_answer(self):
        spec = self.reservation()
        slot = spec["actions"]["slot"]
        ready = self.step(offer=spec)
        trackers = {k: v["tracker"] for k, v in spec["actions"].items()}
        for change in (dict(state="unavailable"), dict(use="evening slot", state="answered", answer="Yes."),
                       dict(source="another", state="answered", answer="Yes.")):
            checked = self.revisit_choice(spec, ready, trackers=dict(trackers, slot=dict(slot["tracker"], **change)))
            self.assertEqual(checked["reopen"], ["slot"])
            self.assertFalse(checked["changes"]["slot"]["answered"])
            self.assertNotIn("must decide", checked["owner"])
        answer = dict(slot["tracker"], revision="r2", state="answered", answer="Decline.")
        settled = self.revisit_choice(spec, ready, trackers=dict(trackers, slot=answer))
        self.assertFalse(settled["hold"])
        self.assertTrue(settled["changes"]["slot"]["answered"])
        self.assertEqual(settled["retired"], ["slot"])
        self.assertNotIn("slot", settled["unchanged"])
        self.assertIn("No repeat request", settled["opening"])
        self.assertNotIn("15:00", settled["owner"])
        self.assertEqual(settled["reported"]["actions"]["slot"]["tracker"]["state"], "open")
        slot["tracker"].update(state="answered", answer="Decline.")
        answered = self.step(offer=spec)
        result = self.revisit_choice(spec, answered, choice=dict(spec["choice"], now="2027-01-01T16:00:00Z"))
        self.assertFalse(result["hold"])
        self.assertTrue(result["changes"]["slot"]["answered"])
        self.assertIn("No repeat request", result["opening"])
        self.assertNotIn("15:00", result["owner"])
        self.assertNotIn(slot["do"], result["owner"])
        slot["tracker"] = dict(source="booking", revision="r2", use="morning slot", state="open")
        slot["request"]["mode"] = "verify"
        pending = self.step(offer=spec)
        self.assertIn("Possible cutoff", pending["opening"])
        self.assertNotIn("Decision due", pending["owner"])
        slot["request"].pop("deadline")
        self.assertIn("Timing uncertain", self.step(offer=spec)["owner"])
        slot["request"] = dict(mode="secured", use="morning slot", role="dispatcher", evidence=["outside:fix"])
        secured = self.step(offer=spec)
        self.assertIn("No reply needed", secured["opening"])
        self.assertNotIn("15:00", secured["owner"])
        slot["request"]["evidence"] = ["outside:policy"]
        self.assertIn("slot", self.step(offer=spec)["issues"])

    def test_previous_account_facts_budget_is_preserved(self):
        self.start()
        facts = ["a" * 8200]
        reply = account.handle(self.g, "account", dict(question="Proceed?", facts=facts))
        self.assertEqual(reply["journal"]["facts"], facts)

    def test_same_action_different_consequence_of_waiting_and_recheck(self):
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        action = offer["actions"]["shorten"]
        first = action["opening"] = dict(direction="now", purpose="Avoid a missed handoff.",
                                         limit="alternate", evidence="outside:alternate",
                                         proceed="Installation can continue.",
                                         without="Without approval the early slot expires.",
                                         keep="The longer run covers older clients.",
                                         check="Compare the two clients.")
        urgent = self.step(offer=offer)
        self.assertFalse(urgent["hold"])
        first.update(direction="before", without="Without direction we use the reversible trial.")
        choice = self.step(offer=offer)
        self.assertFalse(choice["hold"])
        self.assertEqual(urgent["handoff"]["answer"], choice["handoff"]["answer"])
        for reply, timing in ((urgent, "Direction needed now."), (choice, "You can redirect")):
            opening = reply["opening"]
            self.assertTrue(reply["owner"].startswith(opening))
            self.assertTrue(opening.startswith(action["do"]))
            for line in (timing, first["purpose"], first["limit"], first["proceed"], first["keep"], first["check"],
                         first["evidence"], action["reopen"]):
                self.assertIn(line, opening)
        self.assertIn("expires", urgent["opening"])
        self.assertNotIn("expires", choice["opening"])
        self.assertIn("reversible trial", choice["opening"])
        args = dict(handoff=choice["handoff"], sources=offer["sources"], shown=choice["owner"],
                    trackers=dict(shorten=action["tracker"]))
        self.assertFalse(account.revisit(self.g, args)["hold"])
        self.assertTrue(account.revisit(self.g, dict(args, shown=urgent["owner"]))["hold"])
        first.update(direction="fact", check="Verify the spelling.",
                     without="Continue with the other addresses.", proceed="Prepare the list.")
        missing = self.step(offer=offer)
        self.assertIn("No ruling needed.", missing["opening"])
        self.assertIn("Verify the spelling.", missing["opening"])
        first.update(direction="optional", without="Use the verified spelling.")
        first.pop("check")
        supplied = self.step(offer=offer)
        self.assertIn("No reply needed.", supplied["opening"])
        self.assertNotIn("Verify the spelling.", supplied["opening"])
        self.assertEqual(supplied["handoff"]["answer"], missing["handoff"]["answer"])
        first.update(limit="Broader than the checked limit.")
        held = self.step(offer=offer)
        self.assertIn("Opening loses", str(held["issues"]))
        self.assertNotIn("Shorten.", held["owner"])
        self.assertNotIn(first["without"], held["opening"])
        self.assertIn(action["fallback"], held["opening"])
        # A conflicting owner draft from a previous reader cannot be trusted
        # merely because the recipient confirms they saw those same words.
        old = deepcopy(held["handoff"])
        old["owner"] = held["opening"] + "\n" + choice["owner"]
        with self.assertRaisesRegex(ValueError, "actual proposed text"):
            account.revisit(self.g, dict(args, handoff=old, shown=old["owner"]))
        first.update(limit="alternate", evidence="outside:scope")
        self.assertIn("relevant source", str(self.step(offer=offer)["issues"]))

    def test_challenge_the_premise_or_repair_the_handoff_at_the_same_headline(self):
        offer = self.verify()
        banner = "Protect the earlier slot."
        offer["warning"] = banner
        other = dict(offer["actions"]["shorten"], do="Keep setup.", fallback="Wait on setup.")
        offer["actions"]["setup"] = other
        offer["answer"] += "\nKeep setup.\nWait on setup."
        # Deliberately leave the decisive condition out of the answer in every trial.
        key = "outside:scope"
        self.step(read=dict(route="external", id="scope", source="scope", revision="v1",
                            passage="Original", conditions=["Only here."]))
        offer["actions"]["shorten"]["required"] = ["outside:policy", "outside:fix", key]
        unknown = self.step(offer=offer)
        self.assertIn("Not assessed", str(unknown["issues"]))
        self.assertEqual(unknown["coverage"]["unassessed"], [key])
        offer["actions"]["shorten"]["required"].remove(key)
        treatment = self.assessments[key]
        treatment["basis"] = ["outside:fix"]
        # The reader checks declared dependencies, not whether "Test" proves
        # this interpretation. A reviewer must challenge this mistaken dismissal.
        treatment["because"] = "The test covers every site."
        self.step(assess={key: treatment})
        mistaken = self.step(offer=offer)
        self.assertFalse(mistaken["hold"])
        premise = mistaken["handoff"]["premises"][key]
        self.assertEqual(premise["conditions"], ["Only here."])
        self.assertEqual(premise["assessment"]["because"], "The test covers every site.")
        self.step(assess={key: dict(by="specialist", checked="original", state="conditional",
                                     clause="policy", parts=[dict(clause="Only here.")], on=["shorten"],
                                     because="The limit applies.")})
        omitted = self.step(offer=offer)
        self.assertIn("Missing from answer", str(omitted["issues"]))
        for held in (unknown, omitted):
            self.assertEqual(set(held["issues"]), {"shorten"})
            self.assertTrue(held["owner"].startswith(banner))
            self.assertIn("Keep the full check.", held["owner"])
            self.assertIn("Keep setup.", held["owner"])
        self.step(read=dict(route="external", id="fix", source="fix", revision="v2",
                            passage="Here and other sites passed independently."))
        offer["sources"]["fix"] = "v2"
        treatment["because"] = "Independent coverage for both sites."
        self.step(assess={key: treatment, "outside:fix": self.assessments["outside:fix"]})
        supported = self.step(offer=offer)
        self.assertFalse(supported["hold"])
        for trial in (unknown, mistaken, omitted, supported):
            self.assertEqual(trial["handoff"]["answer"], offer["answer"])
        self.assertEqual(supported["handoff"]["premises"]["outside:fix"]["revision"], "v2")

    def test_an_exclusion_needs_an_independent_basis_and_remains_revisable(self):
        offer = self.verify()
        denied = self.step(offer=offer)
        self.assertIn("Verify exclusion grounds", str(denied["issues"]))
        self.assertNotIn("Shorten.", denied["owner"])
        self.assertIn("Keep the full check.", denied["owner"])
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        late = self.step(offer=dict(offer, warning="Do not proceed."), remaining=0)
        self.assertTrue(late["hold"])
        self.assertTrue(late["owner"].startswith("Do not proceed."))
        self.assertTrue(self.step(offer=offer)["hold"])
        allowed = self.step(offer=offer, remaining=2)
        self.assertFalse(allowed["hold"])
        self.assertEqual(allowed["handoff"]["premises"]["outside:scope"]["assessment"]["because"],
                         "Apparently fixed.")
        args = dict(handoff=allowed["handoff"], shown=allowed["owner"], sources=self.opened,
                    trackers=dict(shorten=offer["actions"]["shorten"]["tracker"]))
        self.assertFalse(account.revisit(self.g, args)["hold"])
        changed = account.revisit(self.g, dict(args, sources=dict(self.opened, fix="v2")))
        self.assertEqual(changed["reopen"], ["shorten"])
        for value, reason in ((None, "Unavailable"), ("v2", "Changed")):
            result = account.revisit(self.g, dict(args, sources=dict(self.opened, fix=value)))
            self.assertIn(reason, str(result["changes"]["shorten"]))
        self.assertIn("Unchecked", str(account.revisit(self.g, dict(args, sources={}))["changes"]))
        for k in ("answer", "owner", "binding"):
            broken = dict(args["handoff"])
            broken[k] += " Revised"
            with self.assertRaises(ValueError):
                account.revisit(self.g, dict(args, handoff=broken))

    def test_arrival_during_offer_returns_only_warning_and_fallback_until_refresh(self):
        import participate
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        saved = deepcopy(self.journal)
        prior = self.g.initial
        head = "at:" + self.g.host.project + ":0:1"
        self.assertNotEqual(prior, head)
        self.assertFalse(self.step(offer=offer)["hold"])
        with patch.object(self.g, "verify", return_value=head):
            shifted = participate.handle(self.g, dict(op="account", journal=saved, offer=offer))
        self.assertTrue(shifted["hold"])
        self.assertEqual(shifted["later"], head)
        self.assertNotIn("handoff", shifted)
        self.assertNotIn("draft", shifted)
        self.assertIn("Unverified", shifted["owner"])
        self.assertIn("Keep the full check.", shifted["owner"])
        self.assertNotIn("Shorten.", shifted["owner"])
        self.assertEqual(shifted["journal"]["trace"][:-1], saved["trace"])
        self.g.initial = head
        self.journal = shifted["journal"]
        result = self.step(**shifted["resume"])
        self.assertEqual((result["before"], result["at"]), (prior, head))
        self.assertFalse(result["reopen"])
        self.assertFalse(self.step(offer=offer)["hold"])

    def test_successor_rechecks_unexamined_matches_on_an_untrusted_account(self):
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        with patch("decision_sources.watch", return_value=["unopened"]):
            held = self.step(offer=offer)
            packet = held["handoff"]
            packet["holds"] = {}
            packet["owner"] = packet["answer"] + "\n" + packet["coverage"]
            tracker = dict(shorten=offer["actions"]["shorten"]["tracker"])
            checked = account.revisit(self.g, dict(handoff=packet, shown=packet["owner"], sources=self.opened,
                                                   trackers=tracker))
        self.assertEqual(checked["reopen"], ["shorten"])
        self.assertIn("Unexamined matches", str(checked["changes"]))

    def test_refresh_checks_membership_without_completing_an_interrupted_amendments_walk(self):
        self.base["entry"] = dict(amendments=[dict(source="desk", revision="1")])
        for _ in range(13):
            self.feed.append(dict(note="A change.", source="desk", source_revision="1"))
        self.start()
        self.g.host.read = lambda at, keys: dict(reports=self.feed.events if "source:desk" in keys else [])
        selector = dict(route="amendments")
        with patch.object(self.g.host, "read", side_effect=ValueError("Interrupted.")):
            self.assertTrue(self.step(read=selector)["gaps"])
        self.assertEqual(self.step(refresh=True)["coverage"]["amendments"], "incomplete")
        page = self.step(read=selector)
        self.assertTrue(page["gaps"])
        self.assertEqual(self.step(read=page["next"])["coverage"]["amendments"], "checked")
        # A refresh replays the default first page internally. Without
        # any membership change, the completed walk stays complete.
        same = self.step(refresh=True)
        self.assertEqual(same["coverage"]["amendments"], "checked")
        self.assertFalse(same["changed_routes"])
        self.assertEqual(same["coverage"]["opened"], 0)

    def amendment_account(self, revisions):
        import upkeep
        from test_upkeep import Store
        store = Store()
        store.project = self.feed.project
        self.feed.events = store.rows
        self.base["entry"] = dict(amendments=[dict(source="notices", revision=r) for r in revisions])
        offer = self.reservation()
        self.g.host.read = store.read
        self.g.host.head = lambda at=None: dict(pin=at) if at else self.feed.head()
        selector = dict(route="amendments")
        self.assertFalse(self.step(read=selector)["items"])
        ready = self.step(offer=offer)
        self.assertFalse(ready["hold"])

        def add(revision, **extra):
            record = dict(kind="observation", subjects=["desk"], source="notices", revision=revision,
                          passage="Office supplies.")
            return store.dispatch(upkeep.finding(dict(record, **extra)))["receipt"]

        return offer, ready, add

    def renew(self):
        self.g.initial = self.feed.head()["pin"]
        return self.step(refresh=True)

    def test_amendment_scope_on_offer_and_return_is_independent_of_refresh_page_size(self):
        offer, ready, add = self.amendment_account(["v1"])
        selector = dict(route="amendments")
        watched = deepcopy(offer)
        watched["actions"]["pickup"]["watch"] = [dict(route="source", value="notices")]
        watching = self.step(offer=watched)
        self.assertFalse(watching["hold"])
        for count in (1, 12, 13):
            while len(self.feed.events) < count:
                add("v1", passage="Verify booking." if len(self.feed.events) == 1 else "Office supplies.")
            current = self.renew()
            self.assertEqual(current["coverage"]["inspect_routes"], [selector])
            self.assertEqual(self.step(offer=offer)["pending_scope"], sorted(offer["actions"]))
            scopes = {row["receipt"]: dict(by="reader", at=current["at"], because="Checked the original.",
                       on=["slot"] if row["event"] == 2 else []) for row in self.feed.events}
            affected = set() if count == 1 else {"slot"}
            args = dict(sources=dict(offer["sources"], notices="v1"), amendments=scopes)
            revised = self.step(offer=dict(offer, **args))
            self.assertEqual(set(revised["issues"]), affected)
            self.assertEqual(revised["coverage"]["inspect_routes"], [selector])
            returned = self.revisit_choice(offer, ready, **args)
            self.assertEqual(set(returned["reopen"]), affected)
            self.assertEqual(set(returned["unchanged"]), offer["actions"].keys() - affected)

            # A route on pickup does not classify a match for the slot.
            waiting = self.revisit_choice(watched, watching)
            self.assertEqual(waiting["reopen"], ["pickup"])
            self.assertEqual(waiting["pending_scope"], ["shorten", "slot"])
            for reply in (self.step(offer=watched), waiting):
                self.assertNotIn("dispatcher must decide", reply["opening"])
                self.assertIn("Scope is unknown", reply["owner"])
            both = self.step(offer=dict(watched, **args))
            self.assertEqual(set(both["issues"]), {"pickup"} | affected)
            scoped = self.revisit_choice(watched, watching, **args)
            self.assertEqual(set(scoped["reopen"]), {"pickup"} | affected)
            self.assertEqual(set(scoped["unchanged"]), {"shorten", "slot"} - affected)
            for reply in (both, scoped):
                for field in ("opening", "owner"):
                    self.assertEqual("dispatcher must decide" in reply[field], not affected)

    def test_historical_scope_binds_both_revisions_and_the_current_cutoff(self):
        spec, ready, add = self.amendment_account(["r1", "r2"])
        first = add("r1", passage="Check date.")
        second = add("r2", passage="Check shift.")
        at = self.renew()["at"]
        versions = dict(spec["sources"], notices="r2")
        originals = self.step(read=dict(route="open", receipts=[first, second]))["originals"]
        self.assertEqual([o["value"]["revision"] for o in originals], ["r1", "r2"])
        note = dict(by="reader", at=at, on=[], because="Another booking.")
        old = dict(note, recorded="r1", current="r2")
        both = {first: old, second: note}

        def compare(scopes, sources=versions):
            args = dict(sources=sources, amendments=scopes)
            return self.step(offer=dict(spec, **args)), self.revisit_choice(spec, ready, **args)

        for rid in (None, first, second):
            reviews = dict(both)
            if rid:
                reviews[rid] = dict(reviews[rid], on=["slot"], because="Check booking.")
            sent, later = compare(reviews)
            self.assertEqual(sorted(sent["issues"]), ["slot"] if rid else [])
            self.assertEqual(later["reopen"], sorted(sent["issues"]))
            self.assertIn("Install now.", sent["opening"])
            self.assertEqual(later["opening"], sent["opening"])
        for scopes, current in [(both, spec["sources"]), (both, dict(versions, notices="r3")),
                                ({first: note, second: note}, versions),
                                ({first: dict(old, recorded="r2"), second: note}, versions)]:
            for reply in compare(scopes, current):
                self.assertIn(first, reply["amendment_check"]["open"]["receipts"])
                self.assertTrue(reply["hold"])
        for field in ("recorded", "current"):
            short = old.copy()
            del short[field]
            with self.assertRaises(ValueError):
                compare({first: short, second: note})
        # Reconsidering r1 cannot make it a current positive premise.
        premise = deepcopy(spec)
        premise["actions"]["slot"]["required"].append(first)
        premise["answer"] += "\nCheck date."
        self.step(assess={first: dict(by="reader", state="support", checked="original",
                                      clause="Check date.", because="Old date.")})
        decision = self.step(offer=dict(premise, sources=versions, amendments={second: note}))
        self.assertIn("Changed or unidentified original " + first, decision["issues"]["slot"])
        self.assertIn("Install now.", decision["opening"])
        add("r2")
        self.renew()
        for reply in compare(both):
            self.assertEqual(reply["amendment_check"]["verified"], 0)

    def test_unversioned_scope_requires_exact_recorded_value_and_a_checked_current_revision(self):
        import basis
        spec, ready, _ = self.amendment_account(["r1"])
        watched = deepcopy(spec)
        watched["actions"]["pickup"]["watch"] = [dict(route="source", value="notices")]
        watching = self.step(offer=watched)

        def read(pin, keys):
            rows = self.feed.events[:int(pin.split(":")[-1])]
            return dict(history=[], reports=[r for r in rows if "source:notices" in keys
                                             or "receipt:" + r["receipt"] in keys])

        self.g.host.read = read
        for value in (None, "", " ", "r1"):
            self.feed.append(dict(basis.plain("Verify date.", "notices"), source_revision=value))
            self.feed.events[-1]["run"] = "test"
        rid, empty, space, tagged = [r["receipt"] for r in self.feed.events]
        at = self.renew()["at"]
        self.step(read=dict(route="open", receipts=[rid, empty, space, tagged]))
        versions = dict(spec["sources"], notices="r1")
        short = dict(by="reader", at=at, on=[], because="Separate booking.")
        missing = dict(short, recorded=None, current="r1")
        checked = {rid: missing, empty: dict(missing, recorded=""), space: dict(missing, recorded=" "),
                   tagged: short}
        args = dict(sources=versions, amendments=checked)
        self.assertFalse(self.step(offer=dict(spec, **args))["hold"])
        self.assertFalse(self.revisit_choice(spec, ready, **args)["hold"])
        self.assertEqual(self.revisit_choice(watched, watching, **args)["reopen"], ["pickup"])
        material = dict(checked)
        material[rid] = dict(missing, on=["slot"], because="Undated note disputes the booking.")
        self.assertEqual(self.revisit_choice(spec, ready, sources=versions, amendments=material)["reopen"],
                         ["slot"])
        for key, wrong in ((rid, short), (empty, short), (space, short), (tagged, missing),
                           (rid, dict(missing, recorded="r1")), (rid, dict(missing, recorded="")),
                           (space, dict(missing, recorded="")), (rid, dict(missing, current="r2"))):
            result = self.revisit_choice(spec, ready, sources=versions, amendments={**checked, key: wrong})
            self.assertEqual(result["amendment_check"]["open"]["receipts"], [key])
        for current in (spec["sources"], dict(versions, notices=None), dict(versions, notices=" ")):
            result = self.revisit_choice(spec, ready, sources=current, amendments=checked)
            self.assertEqual(result["amendment_check"]["verified"], 0)
        for wrong in (dict(short, recorded=None), dict(short, current="r1"), dict(missing, current=" "),
                      dict(missing, by=""), dict(missing, because=""), dict(missing, recorded=False)):
            with self.assertRaises(ValueError):
                self.step(offer=dict(spec, sources=versions, amendments={**checked, rid: wrong}))
        # No scope declaration can also stand in for an action's positive premise.
        spec["actions"]["slot"]["required"].append(rid)
        spec["answer"] += "\nVerify date."
        self.step(assess={rid: dict(by="reader", state="support", checked="original",
                                    clause="Verify date.", because="Original note.")})
        with self.assertRaises(ValueError):
            self.step(offer=dict(spec, **args))
        other = {k: v for k, v in checked.items() if k != rid}
        sent = self.step(offer=dict(spec, sources=versions, amendments=other))
        self.assertEqual(list(sent["issues"]), ["slot"])
        self.assertIn("Changed or unidentified original " + rid, sent["issues"]["slot"])

    def test_scope_does_not_hide_unassigned_openings_with_other_obligations(self):
        spec, ready, add = self.amendment_account(["r1"])
        first = add("r1")
        self.renew()
        self.step(read=dict(route="open", receipts=[first]))
        second = add("r1", refs=[first])
        third = add("r1", conditions=["Check dates."])
        refresh = self.renew()
        self.assertEqual(refresh["reopen"], [first])
        checked = dict(by="reader", at=refresh["at"], on=[], because="Other work.")
        self.step(read=dict(route="open", receipts=[second, third]))
        sent = self.step(offer=dict(spec, sources=dict(spec["sources"], notices="r1"),
                                    amendments={rid: checked for rid in [first, second, third]}))
        self.assertEqual(set(sent["coverage"]["unassessed"]), {first, second, third})
        for issues in sent["issues"].values():
            self.assertIn("Unassigned, unassessed sources may affect any action", issues)
        self.assertTrue(sent["hold"])

    def test_scope_batches_check_late_records_and_surface_failed_openings(self):
        spec, ready, add = self.amendment_account(["r1"])
        ids = sorted(add("r1") for _ in range(81))
        at = self.renew()["at"]
        reviews = {rid: dict(at=at, on=[], by="reader", because="Supplies.") for rid in ids}
        args = dict(sources=dict(spec["sources"], notices="r1"), amendments=reviews)
        with patch.object(account.sources, "open_records", wraps=account.sources.open_records) as opened:
            sent = self.step(offer=dict(spec, **args))
        self.assertEqual([len(call.args[2]) for call in opened.call_args_list], [16]*5 + [1])
        self.assertFalse(sent["hold"])
        self.assertFalse(self.revisit_choice(spec, sent, **args)["hold"])
        self.assertEqual(len(sent["amendments"]), 16)
        self.assertEqual(sent["amendment_check"]["omitted"], 65)
        reviews[ids[-1]].update(on=["slot"])
        self.assertEqual(self.revisit_choice(spec, ready, **args)["reopen"], ["slot"])

        original = account.sources.open_records
        def interrupted(host, pin, receipts):
            if ids[20] in receipts:
                raise ValueError("Attachment lookup unavailable")
            return original(host, pin, receipts)

        with patch.object(account.sources, "open_records", side_effect=interrupted):
            waiting = self.step(offer=dict(spec, **args))
        self.assertEqual(waiting["amendment_check"]["open"]["receipts"], ids[16:32])
        self.assertEqual(waiting["amendment_check"]["verified"], 65)
        self.assertIn("slot", waiting["issues"])
        self.assertTrue(all(r["scope"] is None for r in waiting["amendments"]))
        reviews[ids[-1]]["because"] = "a" * 1048576
        with self.assertRaisesRegex(ValueError, "1 MiB"):
            self.step(offer=dict(spec, **args))

    def test_a_report_quoting_a_saved_account_is_not_that_account(self):
        import upkeep
        from test_upkeep import FACT, Store
        store = Store()
        packet = self.step(offer=self.reservation())["handoff"]
        quoted = dict(FACT, passage=account.HEADER + encode(packet).decode())
        rid = store.dispatch(upkeep.finding(quoted))["receipt"]
        with self.assertRaisesRegex(ValueError, "original account note"):
            account.load_packet(store, store.head()["pin"], dict(receipt=rid))

    def test_unconfigured_amendments_visible_even_when_skipped_and_on_revisit(self):
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        skipped = self.step(offer=offer)
        read = self.step(read=dict(route="amendments"))
        self.assertEqual(read["coverage"]["amendments"], "unconfigured")
        self.assertFalse(read["gaps"])
        self.assertFalse(self.step(refresh=True)["changed_routes"])
        asked = self.step(offer=offer)
        for choice in (asked, skipped):
            self.assertFalse(choice["hold"])
            self.assertIn(read["notice"], choice["owner"])
        tracker = dict(shorten=offer["actions"]["shorten"]["tracker"])
        checked = account.revisit(self.g, dict(handoff=asked["handoff"], shown=asked["owner"], sources=self.opened,
                                              trackers=tracker))
        self.assertFalse(checked["hold"])
        self.assertEqual(checked["amendment_notice"], read["notice"])
        stripped = deepcopy(asked["handoff"])
        for field in ("coverage", "owner"):
            stripped[field] = stripped[field].replace(read["notice"], "").rstrip()
        checked = account.revisit(self.g, dict(handoff=stripped, shown=stripped["owner"], sources=self.opened,
                                              trackers=tracker))
        self.assertEqual(checked["reopen"], ["shorten"])
        self.assertIn("omitted amendment limitation", str(checked["changes"]))
        offer["actions"]["shorten"]["watch"].append(dict(route="amendments"))
        self.assertIn("Unchecked route amendments", str(self.step(offer=offer)["issues"]))

    def test_reopened_owner_preserves_the_locally_verified_amendment_gap(self):
        import decision_sources
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        action = offer["actions"]["shorten"]
        offer["actions"]["other"] = dict(action, do="Keep setup.", fallback="Wait on setup.")
        offer["answer"] += "\nKeep setup.\nWait on setup."
        action["opening"] = dict(direction="optional", purpose="Save time.", proceed="Use the new reader.",
                                 without="Continue.", keep="The old run works.", limit="alternate",
                                 evidence="outside:alternate")
        ready = self.step(offer=offer)
        self.assertFalse(ready["hold"])
        notice = decision_sources.NO_AMENDMENTS
        self.assertIn(notice, ready["owner"])
        tracker = action["tracker"]
        later = account.revisit(self.g, dict(handoff=ready["handoff"], shown=ready["owner"],
                                sources=offer["sources"], trackers=dict(shorten=dict(tracker, revision="v2"),
                                                                       other=tracker)))
        self.assertEqual(later["reopen"], ["shorten"])
        self.assertEqual(later["amendment_notice"], notice)
        self.assertIn(notice, later["owner"])
        self.assertIn("Keep setup.", later["owner"])
        self.assertNotIn("Shorten.", later["owner"])
        self.assertNotIn("distinct leads returned", later["owner"])
        self.assertIn("distinct leads returned", later["reported"]["owner"])

    def test_only_the_held_action_uses_the_shared_fallback_even_on_an_old_handoff(self):
        offer = self.verify()
        self.assessments["outside:scope"] = dict(by="inspector", state="conditional", checked="original",
            because="The guard still matters.", clause="Check coverage.", parts=[dict(clause="Only here.")],
            on=["shorten", "other"], basis=["outside:fix"])
        self.step(assess=self.assessments)
        action = offer["actions"]["shorten"]
        offer["actions"]["other"] = dict(action, do="Keep setup.")
        offer["answer"] += "\nKeep setup.\nCheck coverage.\nOnly here."
        warning = offer["warning"] = "Preserve the current slot."
        ready = self.step(offer=offer)
        self.assertFalse(ready["hold"], ready["issues"])
        self.assertTrue(ready["owner"].startswith(warning))
        self.assertNotIn(action["fallback"], ready["owner"].splitlines())
        for name in offer["actions"]:
            self.assertIn("Only if " + name + " is on hold — Keep the full check.", ready["owner"])
        self.assertEqual(ready["handoff"]["answer"], offer["answer"])

        # The previous reader returned the bare answer and counts when there was no opening.
        old = deepcopy(ready["handoff"])
        old["owner"] = offer["answer"] + "\n" + old["coverage"]
        tracker = action["tracker"]
        args = dict(handoff=old, shown=old["owner"], sources=offer["sources"],
                    trackers=dict(shorten=tracker, other=tracker))
        current = account.revisit(self.g, args)
        self.assertFalse(current["hold"])
        self.assertNotIn(action["fallback"], current["owner"].splitlines())
        self.assertEqual(current["reported"], old)
        mismatch = account.revisit(self.g, dict(args, shown=ready["owner"]))
        self.assertEqual(mismatch["reopen"], ["other", "shorten"])
        self.assertIn("Displayed answer differs", str(mismatch["changes"]))
        self.assertNotIn("Keep setup.", mismatch["owner"])
        for shown in (old["owner"] + " ", old["owner"].replace("Shorten.", "Skip.")):
            with self.assertRaises(ValueError):
                account.revisit(self.g, dict(args, handoff=dict(old, owner=shown), shown=shown))

        args["trackers"]["shorten"] = dict(tracker, revision="later")
        later = account.revisit(self.g, args)
        self.assertEqual(later["reopen"], ["shorten"])
        self.assertEqual(later["reported"], old)
        self.assertIn("Tracker changed", str(later["changes"]["shorten"]))
        self.assertTrue(later["owner"].startswith(warning))
        self.assertNotIn("Shorten.", later["owner"])
        for line in ("Hold (shorten). Keep the full check.", "Keep setup.", "Check coverage.", "Only here.",
                     "Only if other is on hold — Keep the full check."):
            self.assertIn(line, later["owner"].splitlines())

    def test_fallback_and_material_clause_can_have_the_same_words(self):
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        action = offer["actions"]["shorten"]
        action["fallback"] = "alternate"
        offer["actions"]["other"] = dict(action, do="alternate")
        offer["answer"] += "\nThe word alternate occurs inside this sentence."
        current = self.step(offer=offer)
        self.assertFalse(current["hold"])
        lines = current["owner"].splitlines()
        for name in offer["actions"]:
            self.assertIn("Evidence (" + name + "). alternate", lines)
            self.assertIn("Only if " + name + " is on hold — alternate", lines)
        self.assertIn("Current (other). alternate", lines)
        self.assertIn("The word alternate occurs inside this sentence.", lines)
        offer["actions"]["shorten"]["tracker"] = dict(action["tracker"], state="unavailable")
        held = self.step(offer=offer)
        self.assertEqual(set(held["issues"]), {"shorten"})
        lines = held["owner"].splitlines()
        self.assertIn("Hold (shorten). alternate", lines)
        self.assertIn("Evidence (other). alternate", lines)
        self.assertIn("Current (other). alternate", lines)
        self.assertIn("Only if other is on hold — alternate", lines)
        self.assertNotIn("alternate", lines)

    def test_conditional_owner_counts_towards_the_saved_draft_limit(self):
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        offer["save"] = dict(source="example", revision="first")
        first = self.step(offer=offer)
        # This field is stored once, outside the current owner text.
        offer["by"] += "x" * (16000 - len(first["draft"]["words"].encode()))
        full = self.step(offer=offer)
        self.assertEqual(len(full["draft"]["words"].encode()), 16000)
        offer["by"] += "x"
        large = self.step(offer=offer)
        self.assertIn("split", large)
        self.assertNotIn("draft", large)
        self.assertEqual(large["owner"], full["owner"])

    def test_only_the_same_successful_check_retires_a_gap_and_preserves_its_history(self):
        offer = self.verify()
        self.assessments["outside:scope"]["basis"] = ["outside:fix"]
        self.step(assess=self.assessments)
        selector = dict(route="source", value="policy")
        with patch.object(self.g.host, "read", side_effect=ValueError("temporarily unavailable")):
            missed = self.step(read=selector)
        self.assertTrue(missed["gaps"])
        self.assertFalse(self.step(read=dict(route="source", value="other"))["gaps"])
        held = self.step(offer=offer)
        self.assertTrue(held["hold"])
        self.assertEqual(held["coverage"]["unresolved_routes"], [selector])
        self.assertFalse(self.step(read=selector)["coverage"]["gaps"])
        self.assertFalse(self.step(offer=offer)["hold"])
        self.assertIn(missed["journal"]["trace"][-1], self.journal["trace"])
        with patch.object(self.g.host, "read", side_effect=ValueError("timed out")):
            failure = self.step(refresh=True)
        self.assertTrue(failure["gaps"])
        self.assertTrue(self.step(offer=offer)["hold"])
        self.assertFalse(self.step(refresh=True)["coverage"]["gaps"])
        self.assertFalse(self.step(offer=offer)["hold"])
        with patch("decision_sources.watch", return_value=["new"]):
            self.assertIn("Unexamined matches", str(self.step(offer=offer)["issues"]))

    def test_a_plan_is_not_evidence_of_service_and_does_not_veto_work(self):
        report = dict(by="reader", source="guide", revision="r1")
        names = [("timeliness", "planned"), ("recovery", "served"), ("display", "deferred"),
                 ("timeliness", "planned"), ("cost", "planned"), ("cost", "served")]
        work = dict(reports=[dict(report, idea=idea, state=state) for idea, state in names],
                    stream=dict(links={"timeliness": ["restore"]}))
        original = deepcopy(work)
        prompts = account.adequacy(work)
        self.assertEqual(work, original)
        item, = prompts["planned_only"]
        self.assertEqual(item["checks"], ["restore"])
        self.assertEqual(item["reports"], [dict(report, position=n) for n in (1, 4)])
        self.assertEqual(prompts["reported_served"], ["recovery"])
        self.assertEqual(prompts["reported_deferred"], ["display"])
        self.assertEqual(prompts["mixed_reports"], ["cost"])
        self.assertNotIn("hold", prompts)

    def test_one_locator_multiple_revisions_do_not_cross_actions(self):
        for key in ("a-earlier", "z-earlier"):
            offer = self.verify()
            self.assessments["outside:scope"]["basis"] = ["outside:fix"]
            self.step(read=dict(route="external", id=key, source="policy", revision="v0", passage="Older."))
            rid = "outside:" + key
            self.assessments[rid] = dict(by="reviewer", state="support", because="Read.", checked="original",
                                          clause="policy")
            self.step(assess=self.assessments)
            offer["actions"]["prior"] = dict(offer["actions"]["shorten"], required=[rid])
            result = self.step(offer=offer)
            self.assertEqual(set(result["issues"]), {"prior"})
            actual = {k: v["tracker"] for k, v in offer["actions"].items()}
            recheck = account.revisit(self.g, dict(handoff=result["handoff"], shown=result["owner"],
                                                  sources=offer["sources"], trackers=actual))
            self.assertEqual(recheck["reopen"], ["prior"])
            self.assertEqual(recheck["unchanged"], ["shorten"])

    def test_omitted_condition_and_misread_are_different(self):
        offer = self.verify()
        a = self.assessments["outside:scope"]
        self.assessments["outside:fix"]["on"] = ["shorten"]
        a.update(state="conditional", checked="original", clause="scope", parts=[dict(clause="Only here.")])
        self.step(assess=self.assessments)
        self.assertIn("Missing from answer", str(self.step(offer=offer)["issues"]))
        offer["answer"] += "\nscope\nOnly here."
        # A human must still catch the wrong paraphrase.
        self.assertFalse(self.step(offer=offer)["hold"])
        self.step(read=dict(route="external", id="fresh", source="memo", revision="1", passage="Question."))
        self.assertIn("outside:fresh", self.step(offer=offer)["coverage"]["unassessed"])
        self.journal["trace"].pop()
        with self.assertRaises(ValueError):
            self.step(offer=offer)

    def test_navigation_preserves_omission_and_old_transport_boundary(self):
        plain = consultation.preview(dict(passage="A"*240 + " unless checked"))
        self.assertTrue(plain["clipped"])
        scoped = consultation.preview(dict(passage="Purpose", conditions=list("abcde"), scope="Trial"))
        self.assertFalse(scoped["clipped"])
        self.assertIn("conditions", scoped["omitted"])
        self.assertEqual(scoped["limits"]["scope"], ["Trial"])
        old = dict(at=self.feed.head()["pin"], matches=[{"excerpt": "A"*100}], reads=[dict(op="original")],
                   scope=consultation.VERIFY)
        with patch("basis.CAP", len(encode(old))):
            result = consultation.add_previews(deepcopy(old), [scoped])
            self.assertLessEqual(len(encode(result)), len(encode(old)))
            self.assertEqual(result["reads"], old["reads"])
            self.assertIn("incomplete", result["scope"])

    def test_sample_matches_current_exclusions_after_revision_or_reopening(self):
        import decision_sources
        from test_upkeep import FACT, Store
        import upkeep
        store = Store()
        rid = store.dispatch(upkeep.finding(FACT))["receipt"]
        trace = [dict(returned=[1]), dict(screened=[1])]
        sample = decision_sources.sample
        self.assertEqual(sample(store.rows, trace, "untouched"), [])
        self.assertEqual(sample(store.rows, trace, "screened"), store.rows)
        trace.extend([dict(openings={rid: {}}), dict(assess={rid: dict(state="exclude")})])
        self.assertEqual(sample(store.rows, trace, "excluded"), store.rows)
        self.assertEqual(sample(store.rows, trace, "screened"), [])
        for correction in (dict(openings={rid: {}}), dict(assess={rid: dict(state="support")})):
            self.assertEqual(sample(store.rows, trace + [correction], "excluded"), [])

    def test_use_record_limits_survive_the_preview_and_deliberate_opening(self):
        import decision_sources
        from test_upkeep import OPEN, Store
        import upkeep
        store = Store()
        assessment = dict(at=store.head()["pin"], decoder="v1", coverage="test", versions=dict(route="1"),
                          matches=0, evidence="limited", support="unchecked", gaps=["Unverified."], reading=None)
        first = store.dispatch(upkeep.finding(dict(OPEN, assessment=assessment)))["receipt"]
        targets = {first: OPEN}
        for kind, extra in (("decision", dict(position="provisional", rule="Only on a copy.", grounds="Read only.",
                                              alternatives=["Wait."], uncertainty="Other uses.", next="Inspect.")),
                            ("delivery", dict(survives="Read only.", uncertainty="Missing run.", check="Recheck.",
                                              draft="0"*64)),
                            ("response", dict(answer="open", reason="Pending check.")),
                            ("effect", dict(outcome="unknown", reason="No report yet.")),
                            ("close", dict(status="transferred", remaining="Retest.", reopen="Change.",
                                           acceptance="Acknowledged."))):
            row = {k: OPEN[k] for k in ("subjects", "source", "revision", "passage", "date", "use", "authority")}
            rid = store.dispatch(upkeep.finding(dict(row, previous=first, kind=kind,
                                                      assessment=assessment, **extra)))["receipt"]
            targets[rid] = extra
        result, _ = decision_sources.open_records(store, store.head()["pin"], list(targets))
        for item in result["originals"]:
            preview = consultation.preview(item["value"])
            self.assertFalse(preview["clipped"])
            limits = preview["limits"]
            keys = (("premises", "deadline", "return_at", "end") if item["receipt"] == first
                    else tuple(targets[item["receipt"]]))
            for k in set(keys) - {"draft"}:
                self.assertIn(k, limits)
            self.assertEqual(limits["assessment_gaps"], ["Unverified."])
            self.assertEqual(item["conditions"], [v for field in limits.values() for v in field])

    def test_work_reader_enforces_the_exact_checked_cutoff(self):
        import decision_sources
        from design_scan import Prefix
        host = self.guard().host
        at = "at:" + host.project + ":0:1"
        prior = "at:" + host.project + ":0:0"
        work = decision_sources.work_reader(Prefix(host, prior, []))
        with patch.object(host, "native") as native:
            for projection in (None, {"example": True}):
                with self.assertRaises(ValueError):
                    work.read(at, proposal=3, projection=projection)
            native.assert_not_called()
            work.read(prior, proposal=3)
            native.assert_called_with("workstream", "--event", "3", "--at", prior)

    def test_session_handles_do_not_cross_sessions_or_expired_grants(self):
        self.base.pop("outbox")
        guard = self.guard(permissions=["catalog"])
        journals = {}

        def call(command, session=journals):
            args = dict(name="commonbasis_read", arguments=dict(request=encode(command).decode()))
            with patch.object(guard.host, "read", return_value=dict(reports=[])), \
                    patch.object(participant_stdio, "Guard", return_value=guard):
                return participant_stdio.call(str(self.path), guard.identity, args, session)

        reply = call(dict(op="account", question="What deserves attention?"))
        import json
        ref = json.loads(reply["content"][0]["text"])["journal"]
        self.assertEqual(len(ref), 64)
        with self.assertRaisesRegex(ValueError, "original stdio"):
            account.handle(guard, "account", dict(journal=ref, refresh=True))
        step = dict(op="account", journal=ref, read=dict(route="source", value="docs"))
        self.assertFalse(call(step)["isError"])
        detail = call(dict(op="account", journal=ref, trail=True))
        self.assertIn("trace", json.loads(detail["content"][0]["text"])["trail"])
        self.assertTrue(call(step, {})["isError"])
        self.write(self.access, dict(guard.grant, until="2001-01-01T00:00:00Z"))
        self.assertTrue(call(step)["isError"])
