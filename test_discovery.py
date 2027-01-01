"""Complete guides and unopened reports. tests/discovery_case.py exercises the archive."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from uuid import UUID

import basis
import consultation
import decision_account as account
import decision_sources as sources
import design_scan
from investigate import digest, encode
import participate
import planning
import upkeep


def rid(n):
    return str(UUID(int=n))


def guide(n, group="standing"):
    return {group: [dict(source=f"source-{i:033d}", revision="r"*64) for i in range(n)]}


def note(n, finding):
    return dict(event=n, receipt=rid(n), kind="receipt", actor="reader", run="test", project=rid(1000),
                finding=finding)


class Guide(unittest.TestCase):
    def test_canonical_byte_limit_and_both_consumers(self):
        for count, size in ((496, 65486), (497, 65618), (520, 68654)):
            entry = guide(count)
            self.assertEqual(len(encode(entry)), size)
            consultation.validate_entry(entry)
        entry["standing"][-1]["source"] += 'café\t"\\'
        entry["standing"][-1]["revision"] += "x" * (consultation.ENTRY_BYTES-len(encode(entry)))
        consultation.validate_entry(entry)
        self.assertEqual(len(encode(entry)), consultation.ENTRY_BYTES)
        entry["standing"][-1]["revision"] += "x"
        with self.assertRaises(ValueError):
            consultation.validate_entry(entry)
        with self.assertRaises(ValueError):
            consultation.validate_entry(dict(terms=["é"*2049]))

    def test_guide_continuation_and_first_read_bound_to_revision(self):
        guard = SimpleNamespace(profile=dict(entry=guide(20)), can=lambda _: False, initial="p")
        first = consultation.handle(guard, dict(op="consult", question="Which work?"))
        more = next(r for r in first["reads"] if r["op"] == "grounds")
        page = consultation.handle(guard, more)
        self.assertEqual(first["through"], page["offset"])
        guard.host = Mock()
        guard.host.head.return_value = dict(pin="q")
        for changed in (dict(more, offset=12), dict(more, at="q"), dict(more, cursor="missing")):
            with self.assertRaises(ValueError):
                consultation.handle(guard, changed)
        guard.profile["entry"]["standing"][-1]["revision"] = "v2"
        with self.assertRaises(ValueError):
            consultation.handle(guard, more)
        with self.assertRaisesRegex(ValueError, "changed entry"):
            participate.handle(guard, first["account"])

    def test_native_boundary_overlap_and_conflicting_batches(self):
        h = Mock(project=rid(1000))
        start, end = [note(n, basis.plain("Gap", "same", str(n))) for n in (1, 2)]
        for route, n, count in (("purposes", 254, 511), ("purposes", 255, 513),
                                ("amendments", 256, 512), ("amendments", 257, 514)):
            batch = guide(n, "standing" if route == "purposes" else "amendments")
            keys = sources.keys(dict(route=route), batch)
            self.assertEqual(len(keys), count)
            h.read.reset_mock()
            h.read.side_effect = [dict(reports=[end]), dict(reports=[start, end])]
            expected = [end] if count <= 512 else [start, end]
            self.assertEqual(sources.read(h, "p", keys), expected)
            calls = [c.args[1] for c in h.read.call_args_list]
            self.assertEqual(set().union(*calls), keys)
            self.assertTrue(all(0 < len(c) <= 512 for c in calls))
        for changed in (dict(end, event=3), dict(end, receipt=rid(8)), dict(end, actor="changed"),
                        dict(start, project="other")):
            h.read.side_effect = [dict(reports=[end]), dict(reports=[changed])]
            with self.assertRaises(ValueError):
                sources.read(h, "p", keys)

    def test_gap_then_complete_retry_across_last_batch_and_result_pages(self):
        h = Mock(project=rid(1000))
        entry = guide(520, "amendments")
        guard = SimpleNamespace(profile=dict(entry=entry), host=h)
        query = dict(route="amendments", limit=1)
        early, late = (note(i, basis.plain("Date", entry["amendments"][i-1]["source"], str(i))) for i in (1, 520))
        journal = dict(configured_amendments=True, trace=[])
        trace = journal["trace"]

        def page(spec):
            reply, step = sources.inspect(guard, h, "p", spec, trace)
            trace.append(dict(step, at="p"))
            return reply

        for head in ([], [early]):
            h.read.side_effect = [dict(reports=head), dict(reports=head), ValueError("interrupted")]
            stopped = page(query)
            self.assertEqual(stopped["items"], [])
            self.assertEqual(account.coverage(journal)["amendments"], "incomplete")
        h.read.side_effect = [dict(reports=[early]), dict(reports=[early]), dict(reports=[late])] * 3
        first = page(query)
        self.assertEqual(account.coverage(journal)["amendments"], "incomplete")
        with self.assertRaises(ValueError):
            page(dict(first["next"], offset=2))
        final = page(first["next"])
        self.assertEqual([r["event"] for p in (first, final) for r in p["items"]], [1, 520])
        self.assertEqual(account.coverage(journal)["amendments"], "checked")
        self.assertEqual(account.coverage(journal)["opened"], 0)
        with self.assertRaises(ValueError):
            page(first["next"])
        self.assertEqual(sources.watch(h, "p", entry, dict(route="amendments")), [rid(1), rid(520)])


class Follow(unittest.TestCase):
    def setUp(self):
        run = dict(project="p", issuer="i", run="42", attempt="1")

        def evidence(n, source, execution=run):
            return note(n, upkeep.finding(dict(kind="observation", subjects=["pickup"], source=source,
                                               revision="v"+str(n), execution=execution, passage="Read the log.",
                                               conditions=["Morning hours."])))

        self.rows = [evidence(1, "gate"), evidence(2, "job"), evidence(3, "gate", dict(run, attempt="2")),
                     evidence(4, "check"), evidence(5, "gate"), note(6, basis.plain("Other", "extra", "v1"))]
        self.at = "at:" + rid(1000) + ":0:6"
        self.host = design_scan.Prefix(Mock(project=rid(1000)), self.at, self.rows)
        self.guard = SimpleNamespace(profile={}, host=self.host)
        self.trace = [dict(returned=[1, 3]), dict(screened=[3])]
        self.start = dict(route="origin", value=rid(1), limit=1)

    def page(self, spec):
        reply, step = sources.inspect(self.guard, self.host, self.at, spec, self.trace)
        self.trace.append(dict(step, at=self.at))
        return reply

    def open(self, n):
        _, step = sources.open_records(self.host, self.at, [rid(n)])
        self.trace.append(step)

    def test_frozen_membership_during_opening_and_separate_execution(self):
        self.open(4)
        first = self.page(self.start)
        self.assertEqual(first["already_open"], 1)
        self.assertEqual(first["total"], 3)
        self.open(2)
        self.open(3)
        second = self.page(first["next"])
        final = self.page(second["next"])
        self.assertFalse(final["gaps"])
        self.assertEqual([(i["event"], i["same_execution"], i["same_locator"], i["screened_before"])
                          for p in [first, second, final] for i in p["items"]],
                         [(2, True, False, False), (3, False, True, True), (5, True, True, False)])
        self.assertEqual([r["event"] for r in self.page(self.start)["items"]], [5])
        self.assertEqual(sources.watch(self.host, self.at, {}, sources.selector(self.start)),
                         [rid(n) for n in range(1, 6)])
        self.assertTrue(all(i["event"] == 6 for i in sources.sample(self.rows, self.trace, "untouched")))

    def test_invalid_origin_preserves_the_existing_trail(self):
        self.rows[5]["finding"] = basis.plain("No location.")
        self.host = design_scan.Prefix(Mock(project=rid(1000)), self.at, self.rows)
        for value in ("gate", rid(42), rid(6)):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.page(dict(route="origin", value=value))
            with self.assertRaises(ValueError):
                sources.watch(self.host, self.at, {}, dict(route="origin", value=value))
        self.assertEqual(len(self.trace), 2)
        with patch.object(self.host, "read", side_effect=OSError("interrupted")):
            gap = self.page(self.start)
        self.assertEqual(gap["retry"], self.start)
        self.assertTrue(gap["gaps"])
        self.assertEqual(self.page(gap["retry"])["total"], 4)

    def test_early_lookup_failure_then_absent_or_later_valid_lead(self):
        query = dict(route="origin", value=rid(7))
        with patch.object(self.host, "read", side_effect=OSError("interrupted")):
            self.assertEqual(self.page(query)["retry"], query)
        trial = dict(at=self.at, trace=list(self.trace))
        with patch.object(self.host, "read", side_effect=OSError("still interrupted")):
            incomplete, _ = account.refresh(self.guard, self.host, self.at, trial)
        self.assertTrue(incomplete["gaps"])
        self.assertNotIn("retired_origins", incomplete)

        refresh, recorded = account.refresh(self.guard, self.host, self.at, trial)
        self.assertFalse(refresh["gaps"])
        self.assertEqual(refresh["retired_origins"], recorded["retired_origins"])
        retired = self.page(query)
        self.assertEqual(retired["retired_origin"], refresh["retired_origins"][0])
        self.assertIsNone(retired["total"])
        self.assertFalse(retired["gaps"])
        with self.assertRaises(sources.InvalidLead):
            sources.watch(self.host, self.at, {}, query)

        later = "at:" + rid(1000) + ":0:7"
        rows = self.rows + [note(7, basis.plain("Date.", "gate", "7"))]
        current = design_scan.Prefix(Mock(project=rid(1000)), later, rows)
        for trace in (trial["trace"], [*trial["trace"], recorded], self.trace):
            changed, check = account.refresh(self.guard, current, later, dict(at=self.at, trace=trace))
            self.assertEqual(changed["changed_routes"], [query])
            self.assertTrue(changed["gaps"])
            self.assertEqual(check["confirmed_origins"], [rid(7)])
            self.assertFalse(sources.unresolved_lead([*trace, check], rid(7)))
            page, _ = sources.inspect(self.guard, current, later, query, trace)
            self.assertEqual([r["event"] for r in page["items"]], [1, 3, 5])
            self.assertFalse(page["gaps"])

    def test_confirmed_origin_cannot_be_retired_by_a_failed_retry(self):
        first = self.page(self.start)
        self.assertTrue(first["gaps"])
        with patch.object(self.host, "read", side_effect=OSError("interrupted")):
            self.assertEqual(self.page(first["next"])["retry"], self.start)
        with patch.object(self.host, "read", return_value=dict(reports=[])):
            with self.assertRaises(sources.InvalidLead):
                self.page(self.start)
        self.assertTrue(self.trace[-1]["gaps"])

    def test_unreadable_candidates_keep_the_walk_and_the_gap(self):
        damaged = note(3, basis.finding(upkeep.MARK + "{", "gate", "v3"))
        rows = [note(n, basis.plain("Date.", "gate", str(n))) if n != 3 else damaged
                for n in range(1, 75)]
        at = "at:" + rid(1000) + ":0:74"
        host = design_scan.Prefix(Mock(project=rid(1000)), at, rows)
        entry = {k: [dict(source="gate", revision="all")] for k in ("standing", "amendments")}
        guard = SimpleNamespace(profile=dict(entry=entry), host=host)
        for route in ("purposes", "amendments", "origin"):
            trace, seen = [], []
            spec = dict(route=route, limit=12)
            if route == "origin":
                spec["value"] = rid(1)
            while spec:
                page, record = sources.inspect(guard, host, at, spec, trace)
                self.assertIn("Unreadable events [3]", page["gaps"])
                self.assertNotIn("retry", page)
                if page["next"]:
                    self.assertIn(record["paging_gap"], record["gaps"])
                trace.append(dict(record, at=at))
                seen.extend(item["event"] for item in page["items"])
                for item in page["items"]:
                    if item["event"] == 3:
                        self.assertTrue(item["incomplete"])
                spec = page["next"]
            first = [3, 1, 2] if route == "purposes" else [2, 3] if route == "origin" else [1, 2, 3]
            self.assertEqual(seen, first + list(range(4, 75)))
            self.assertEqual(page["gaps"], ["Unreadable events [3]"])
        with self.assertRaises(sources.InvalidLead):
            sources.inspect(guard, host, at, dict(route="origin", value=rid(3)), [])
        with self.assertRaises(ValueError):
            sources.watch(host, at, entry, dict(route="origin", value=rid(1)))

    def test_refresh_distinguishes_complete_walks_from_unseen_pages(self):
        rows = [note(n, basis.plain("Date.", "gate", str(n))) for n in range(1, 17)]
        entry = {k: [dict(source="gate", revision="all")] for k in ("standing", "amendments")}
        guard = SimpleNamespace(profile=dict(entry=entry))

        def pinned(events):
            at = "at:" + rid(1000) + ":0:" + str(len(events))
            return design_scan.Prefix(Mock(project=rid(1000)), at, events), at

        host, pin = pinned(rows)
        guard.host = host
        for route in ("purposes", "amendments", "origin"):
            selector = dict(route=route)
            if route == "origin":
                selector["value"] = rid(1)
            trace = []

            def page(spec):
                reply, record = sources.inspect(guard, host, pin, spec, trace)
                trace.append(dict(record, at=pin))
                return reply

            def refresh(events, steps):
                current, at = pinned(events)
                return account.refresh(guard, current, at, dict(at=pin, trace=steps))[0]

            first = page(dict(selector, limit=5))
            _, opening = sources.open_records(host, pin, [rid(i) for i in range(10, 17)])
            partial = refresh(rows, [*trace, opening])
            self.assertTrue(partial["gaps"])
            self.assertEqual(partial["changed_routes"], [selector])
            while first["next"]:
                first = page(first["next"])
            for events in (rows, rows + [note(17, basis.plain("Other."))]):
                result = refresh(events, trace)
                self.assertEqual(result["gaps"], [])
                self.assertEqual(result["changed_routes"], [])
            moved = refresh(rows + [note(17, basis.plain("Date.", "gate", "17"))], trace)
            self.assertEqual(moved["changed_routes"], [selector])
            self.assertFalse(moved["gaps"])
            damaged = [*rows[:-1], note(16, basis.finding(upkeep.MARK + "{", "gate", "16"))]
            self.assertEqual(refresh(damaged, trace)["gaps"], ["Unreadable events [16]"])

    def test_changed_optional_origin_tracks_the_full_set_without_vetoing_neighbors(self):
        guard = SimpleNamespace(host=self.host, profile=dict(audience="team", generation="1",
                                destination="store", project=self.host.project))
        source = dict(route="origin", value=rid(1))
        support = dict(route="source", value="house")
        tracker = dict(source="plan", revision="1", state="open")
        check = dict(do="Inspect.", fallback="Wait.", reopen="A change.", because="Relevant.",
                     alternative="Wait.", required=[rid(1)], challenge=rid(17),
                     independent="Separate sources.", watch=[support], tracker=tracker)
        action = dict(check, do="Keep.", fallback="Recheck.")
        request = dict(by="reader", actions=dict(check=check, other=action),
                       sources={"gate": "1", "house": "1"}, answer="Inspect.\nWait.\nKeep.\nRecheck.\nDate.")
        rows = [note(i, basis.plain("Date.", "gate" if i != 17 else "house", "1")) for i in range(1, 19)]

        def pinned(n):
            at = "at:" + rid(1000) + ":0:" + str(n)
            return design_scan.Prefix(self.host, at, rows[:n]), at

        old, before = pinned(16)
        ready, middle = pinned(17)
        current, at = pinned(18)
        for opened in (0, 3, 4, 7, 15):
            # There are 16 siblings at the final pin. With three or
            # four already open the internal preview straddles twelve.
            _, complete = sources.inspect(guard, old, before, dict(source, limit=16), [])
            trace = [dict(complete, at=before), dict(weigh=dict(remaining=5, required=1, delivery=1))]
            journal = dict(at=before, history=False, configured_amendments=False, trace=trace)
            same, record = account.refresh(guard, ready, middle, journal)
            self.assertFalse(same["changed_routes"])
            trace.append(record)
            ids = [rid(1), rid(17)] + [rid(i) for i in range(17-opened, 17)]
            for offset in range(0, len(ids), 16):
                _, originals = sources.open_records(ready, middle, ids[offset:offset+16])
                trace.append(originals)
            trace.append(dict(assess={i: dict(by="reader", checked="original", state="support",
                                              because="Verified.", clause="Date.", on=["check"]) for i in ids}))
            changed, record = account.refresh(guard, current, at, journal)
            self.assertEqual(changed["changed_routes"], [source])
            self.assertFalse(changed["gaps"])
            trace.append(record)
            self.assertEqual(account.coverage(journal)["inspect_routes"], [source])
            self.assertFalse(account.offer(guard, current, journal, request)["hold"])
            watched = dict(request, actions=dict(check=dict(check, watch=[source]), other=action))
            issues = account.offer(guard, current, journal, watched)["issues"]
            self.assertEqual(issues, {"check": ["Unexamined matches " + str(16-opened)]})
            self.assertEqual(account.coverage(journal)["inspect_routes"], [source])
            spec = dict(source, limit=1)
            while spec:
                page, record = sources.inspect(guard, current, at, spec, trace)
                trace.append(dict(record, at=at))
                spec = page["next"]
                if spec:
                    self.assertTrue(account.coverage(journal)["gaps"])
                    self.assertEqual(account.coverage(journal)["inspect_routes"], [source])
            self.assertEqual(page["items"][0]["event"], 18)
            self.assertNotIn("inspect_routes", account.coverage(journal))
            self.assertEqual(account.offer(guard, current, journal, watched)["issues"], issues)

    def test_no_mix_after_refresh_no_guess_on_failure(self):
        first = self.page(self.start)
        self.trace.append(dict(rechecks={}))
        with self.assertRaises(ValueError):
            self.page(first["next"])
        with patch.object(self.host, "read", side_effect=ValueError("not available")):
            stopped = self.page(self.start)
        self.assertTrue(stopped["gaps"])
        self.assertEqual(stopped["items"], [])
        self.assertIsNone(stopped["next"])

    def test_no_comparison_no_report_and_conflicting_reports(self):
        value = dict(subjects=["idea:delivery", "idea:rollout", "idea:accessibility", "idea:storage"])
        self.assertNotIn("states", sources.comparison([], self.at, value))
        states = {"delivery": ["planned", "served"], "rollout": ["deferred"], "accessibility": [],
                  "storage": ["planned"]}
        reports = [dict(idea=k, state=s) for k in states for s in states[k]]
        trace = [dict(work=dict(reports=reports), at=self.at, gaps=[])]
        self.assertEqual(sources.comparison(trace, self.at, value)["states"], states)
        self.assertNotIn("states", sources.comparison(trace, "later", value))

    def test_a_new_interpretation_of_a_saved_account_reports_its_own_question_and_inputs(self):
        prior = dict(question="What did the test cover?", because="Older report.", exception="A new test.")
        for lesson in (prior, None):
            packet = dict(format="decision-account/1", lesson=lesson, premises={rid(1): {}, rid(2): {}})
            raw = planning.HEADER + encode(packet).decode()
            newer = dict(passage=raw, kind="interpretation", refs=[rid(5)], previous=None,
                         conditions=["question:Which edition was checked?", "exception:An independent original."])
            self.assertEqual(planning.prior(newer), (dict(question="Which edition was checked?",
                                                       exception="An independent original."), [rid(5)]))
            self.assertEqual(planning.prior(dict(passage=raw, kind="note")),
                             (prior, [rid(1), rid(2)]) if lesson else None)

    def test_one_selected_reason_no_private_query_or_assumed_standing(self):
        spec = dict(route="reason", value=rid(1), question="Need a local copy?", use="Hosted only.",
                    exception="Offline use.", reopen="When adding a download.")
        self.open(1)
        with self.assertRaises(ValueError):
            self.page(spec)
        self.trace.append(dict(assess={rid(1): dict(by="Reader", state="exclude", because="Served remotely.",
                                                  basis=["outside:private"], on=["secret"])}, beliefs=["private"]))
        proposal = self.page(spec)
        self.assertNotIn("private", str(proposal))
        self.assertNotIn("secret", str(proposal))
        self.assertEqual(proposal["reason"]["revision"], "v1")
        draft = proposal["draft"]
        self.assertEqual(draft["receipt"], rid(1))
        lesson, refs = planning.prior(dict(draft["changes"], passage="Value", refs=[rid(1)], previous=None))
        self.assertEqual(refs, [rid(1)])
        self.assertEqual(lesson["reopen"], spec["reopen"])
        self.assertIn("Original condition: Morning hours.", draft["changes"]["conditions"])
        self.open(1)
        with self.assertRaises(ValueError):
            self.page(spec)
