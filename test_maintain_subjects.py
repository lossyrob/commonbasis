"""Offline subject checks and an opt-in, synthetic two-pin CLI handoff."""

import argparse
from collections import defaultdict
from contextlib import closing
import gc
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import tracemalloc
import unittest
from unittest.mock import Mock, patch
import uuid

import maintain_subjects as subjects


def attempt(n, selector, **result):
    return dict(id=str(n), seq=n, session="one", operation_id="search", operation="discover",
                pin="at:p:0:0", request=dict(selector=selector), result=result,
                status="ok", elapsed_ms=5, bytes=50)


def publication(n, event, key, source):
    claim = dict(id=key, text="Check scope", scope="local")
    change = dict(claim=claim, evidence=[dict(source=source)],
                  reason="Why", holds="Here", unknown="Elsewhere", next="Check")
    return dict(revision=n, event=event, change=change, reviewer=f"reader-{n}")


class SubjectTests(unittest.TestCase):
    def test_revisit_counts_toward_source_effort(self):
        lookup = attempt(1, {"source": "tests/x"})
        lookup["operation"] = "revisit"
        self.assertEqual(subjects.selector(lookup), (("source", "tests/x"),))

    def test_consequence_without_traffic_beats_retries(self):
        work = [dict(question="Can we proceed?", source="next", revision="2",
                     consequence="The handoff changes who acts")]
        retries = [attempt(i, {"text": "routine"}, miss=True) for i in range(12)]
        result = subjects.discover("p", "at:p:0:0", None, [], [], work, retries)
        upcoming, search = result["candidates"]
        self.assertEqual(upcoming["work"], work)
        self.assertNotIn("effort", upcoming)
        self.assertEqual(search["effort"]["misses"], 12)
        self.assertEqual(search["effort"]["known_bytes"], 600)
        self.assertEqual(search["effort"]["client_ms"], 60)

    def test_impact_pages_and_retries_count_as_effort_not_consequences(self):
        rows = [dict(attempt(i, {"source": "driver"}, count=1, after=offset, more=True),
                     operation="impact") for i, offset in enumerate([0, 1, 1], 1)]
        selectors = [{"receipt": "row"}, {"event": 12}, {"claim": "promise"}]
        for selector in selectors:
            rows.append(dict(attempt(len(rows)+1, selector, miss=True, total=0), operation="impact"))
        rows.append(dict(attempt(7, {}), operation="history"))
        args = argparse.Namespace(project="p", at="at:p:0:0", expect_destination="verified",
                                  since=None, change=["driver", "B"], activity_through=None)
        with tempfile.TemporaryDirectory() as tmp:
            args.work = Path(tmp) / "work.json"
            args.work.write_text(json.dumps([dict(question="Ready?", consequence="Wait",
                                                   source="rare", revision="B")]))
            with patch.object(subjects.Reader, "pages", side_effect=[[], [], [], []]), \
                    patch.object(subjects.Reader, "read", side_effect=[
                        dict(client_capture=False, tables_visible=True),
                        dict(through=7, cleared_through=0, after=0, attempts=rows, next_after=None)]) as read:
                off = subjects.scan(args)
                read.assert_not_called()
                args.activity_through = 7
                on = subjects.scan(args)
        self.assertEqual(off["change"], on["change"])
        self.assertEqual(off["candidates"], on["candidates"][:1])
        self.assertEqual(on["candidates"][0]["anchor"], {"source": "rare"})
        self.assertEqual(on["activity"]["attempts"], 7)
        source, *others = on["candidates"][1:]
        self.assertEqual(source["anchor"], {"source": "driver"})
        self.assertEqual([r["after"] for r in source["effort"]["trail"]], [0, 1, 1])
        self.assertEqual([c["anchor"] for c in others], selectors)
        self.assertTrue(all(c["effort"]["misses"] == 1 for c in others))

    def test_impact_effort_preserves_focus_only_when_recorded(self):
        selector = {"source": "driver"}
        request = dict(selector=selector, checks=True, at="at:p:0:3", after=2, limit=1)
        failed = dict(attempt(1, selector), operation="impact", status="error", request=request,
                      result=None, pin=None)
        retry = dict(attempt(2, selector, checks_only=True, all_items=6, after=2, count=1),
                     operation="impact", request=request, pin=request["at"])
        # Newer readers report the unfiltered count on a checks-only miss.
        present, absent = [dict(attempt(i, selector, checks_only=True, all_items=n, total=0, miss=True),
                                operation="impact", request=dict(selector=selector, checks=True))
                           for i, n in [(3, 1), (4, 0)]]
        ordinary = dict(attempt(5, selector, total=0, miss=True), operation="impact")
        data = subjects.discover("p", "at:p:0:0", None, [], [], [], [failed, retry, present, absent, ordinary])
        candidate, = data["candidates"]
        effort = candidate["effort"]
        self.assertEqual((effort["attempts"], effort["failures"], effort["misses"]), (5, 1, 3))
        failure, success, empty, missing, older = effort["trail"]
        self.assertEqual(failure["requested"], dict(checks=True, at="at:p:0:3", after=2, limit=1))
        self.assertEqual(failure["requested"], success["requested"])
        self.assertIsNone(failure["pin"])
        self.assertNotIn("after", failure)
        self.assertTrue(empty["checks_only"] and missing["checks_only"])
        self.assertEqual([r["all_items"] for r in (success, empty, missing)], [6, 1, 0])
        for row in (failure, older):
            self.assertNotIn("all_items", row)
            self.assertNotIn("checks_only", row)

    def test_full_page_with_unmatched_exact_selector_is_not_a_miss(self):
        selector = {"text": "approval", "source": "elsewhere"}
        full = attempt(1, selector, count=20, total=57, miss=False, more=True,
                       unmatched=["source"])
        result = subjects.discover("p", "at:p:0:0", None, [], [], [], [full])
        item, = result["candidates"]
        self.assertEqual(item["anchor"], selector)
        self.assertEqual(item["effort"]["misses"], 0)
        self.assertEqual(item["effort"]["unmatched_attempts"], 1)
        self.assertTrue(item["effort"]["trail"][0]["more"])

    def test_pages_hold_pin_and_refuse_missing_coverage(self):
        reader = subjects.Reader(argparse.Namespace(project="p", at="at:p:0:2"))
        page = dict(project="p", pin="at:p:0:2", reports=[], next_cursor="next")
        reader.read = Mock(side_effect=[page, dict(page, pin="at:p:0:3", next_cursor=None)])
        with self.assertRaisesRegex(ValueError, "pin changed"):
            list(reader.pages("reports", "reports"))
        with self.assertRaisesRegex(ValueError, "incomplete"):
            subjects.discover("p", "at:p:0:2", None, [], [], [], [])

    def test_cleared_activity_and_disabled_capture_are_not_zero_demand(self):
        reader = subjects.Reader(argparse.Namespace(activity_through=8))
        status = dict(client_capture=False, tables_visible=False)
        reader.read = Mock(return_value=status)
        self.assertEqual(reader.activity()[0]["coverage"], "unavailable")
        page = dict(through=8, cleared_through=5, after=0, attempts=[{"seq": 7}], next_after=7)
        reader.read = Mock(side_effect=[dict(status, tables_visible=True), page,
                                       dict(page, after=7, attempts=[{"seq": 8}], next_after=None)])
        coverage, _ = reader.activity()
        self.assertEqual(coverage["cleared_through"], 5)
        reader.read.assert_called_with("activity", "--after", "7", "--through", "8", "--limit", "500")

    def test_earlier_selection_is_not_current_citation_or_a_new_link(self):
        history = [publication(1, 2, "limits", "file"), publication(2, 3, "limits", "new"),
                   publication(3, 4, "run", "file")]
        row = dict(event=1, receipt="a", actor="owner", run="one", finding=dict(source="file", note="A"))
        report = dict(arrival=row, open_challenges=[], coverage="whole", evaluations=[
            dict(claim="limits", revision=1, disposition="incorporated", reason="Originally")])
        data = subjects.discover("p", "at:p:3:4", None, history, [report], [], [])
        item = next(c for c in data["candidates"] if c["anchor"] == {"source": "file"})
        self.assertEqual([r["via"] for r in item["routes"]], ["citation", "earlier selection"])
        self.assertEqual([m["target"] for m in item["mentions"]], ["run"])

        reply = dict(event=5, receipt="b", actor="owner", run="two",
                     finding=dict(note="Wrong scope", relation={"challenges": "a"}))
        objection = dict(arrival=reply, open_challenges=["limits"], coverage="none", evaluations=[])
        later = subjects.discover("p", "at:p:3:5", "at:p:3:4", history, [report, objection], [], [])
        self.assertEqual(later["reviewed"]["limits"]["open_objections"], ["b"])
        self.assertEqual(later["receipts"]["a"]["evaluations"],
                         [dict(report["evaluations"][0], reviewer="reader-1")])

    def test_reviewed_name_is_not_a_topic_hit_and_changed_search_has_cost(self):
        history = [publication(1, 1, "subject-limits", "instructions")]
        searches = [dict(attempt(1, {"topic": "subject-limits"}, miss=True), operation="context")]
        searches.extend(dict(attempt(i, {"changed_targets": True}, miss=True), operation="find")
                        for i in (2, 3))
        result = subjects.discover("p", "at:p:1:1", None, history, [], [], searches)
        claim, topic, changes = [next(c for c in result["candidates"] if k in c["anchor"])
                                 for k in ("claim", "topic", "changed_targets")]
        self.assertNotIn("effort", claim)
        self.assertNotIn("suggestions", topic)
        self.assertEqual(topic["same_spelling_as"], "subject-limits")
        self.assertEqual(topic["existing_subjects"], [])
        self.assertEqual(changes["effort"]["misses"], 2)
        self.assertEqual(changes["effort"]["known_bytes"], 100)

    def test_upcoming_file_finds_existing_subject_without_terms_or_traffic(self):
        history = [publication(1, 1, "subject-assembly", "guide.md")]
        work = [dict(question="What can proceed?", source="guide.md", revision="B",
                     consequence="Check the handoff")]
        result = subjects.discover("p", "at:p:1:1", "at:p:1:1", history, [], work, [])
        candidate, = result["candidates"]
        self.assertEqual(candidate["routes"], [dict(via="citation", target="subject-assembly", revision=1)])
        self.assertEqual(candidate["existing_subjects"], ["subject-assembly"])
        self.assertEqual(candidate["mentions"], [])

    def test_other_citation_does_not_mask_a_subject_on_the_same_file(self):
        history = [publication(1, 1, "limits", "instruction"),
                   publication(2, 2, "participation", "guide.md"),
                   publication(3, 3, "subject-assembly", "guide.md")]
        history[-1]["change"]["claim"]["links"] = [
            dict(kind="mentions", target="limits", revision=1, reason="Check the original")]
        work = [dict(question="Which limits apply?", source="guide.md", revision="B",
                     consequence="Confirm the handoff")]
        result = subjects.discover("p", "at:p:3:3", "at:p:3:3", history, [], work, [])
        candidate, = result["candidates"]
        self.assertEqual([(r["via"], r["target"], r["revision"]) for r in candidate["routes"]],
                         [("citation", "participation", 2), ("citation", "subject-assembly", 3)])
        self.assertEqual(candidate["existing_subjects"], ["subject-assembly"])
        self.assertEqual([m["target"] for m in candidate["mentions"]], ["participation"])
        self.assertFalse(candidate["receipts"])

    def test_withdrawn_topic_and_replacement_remain_distinct(self):
        original = "a0000000-1111-4444-8888-000000000000"
        source = f"commonbasis:relevance:v1:{original}:topic:subject-a"
        reports = []
        for rid, finding in [(original, dict(note="original")),
                             ("old", dict(note="earlier reason", source=source)),
                             ("reply", dict(note="wrong", relation={"withdraws": "old"})),
                             ("new", dict(note="new reason", source=source))]:
            row = dict(event=len(reports)+1, receipt=rid, actor="editor", run="test", finding=finding)
            reports.append(dict(arrival=row, open_challenges=[], coverage="none", evaluations=[]))
        reports[1].update(coverage="whole", evaluations=[
            dict(claim="limits", revision=1, disposition="incorporated", reason="Initial use")])
        reports[2]["arrival"]["event"] = 4
        reports[2]["open_challenges"] = ["limits"]
        reports[3]["arrival"]["event"] = 5
        data = subjects.discover("p", "at:p:1:5", None, [publication(1, 3, "limits", "file")],
                                 reports, [], [])
        item = next(c for c in data["candidates"] if c["anchor"] == {"topic": "subject-a"})
        self.assertEqual(item["receipts"], [original, "new"])
        self.assertEqual([s["withdrawn"] for s in item["suggestions"]], [["old"], []])
        self.assertEqual(data["receipts"]["old"]["excerpt"], "earlier reason")
        self.assertEqual(data["receipts"]["old"]["evaluations"][0]["reason"], "Initial use")
        self.assertEqual(item["mentions"], [])
        self.assertFalse(data["subjects"])


class ChangeTests(unittest.TestCase):
    def test_option_like_change_values_are_literal_and_cannot_override_a_pair(self):
        argv = ["scanner", "--client", str(Path(__file__).resolve()), "--backend", "local",
                "--project", str(uuid.uuid4()), "--expect-destination", "verified", "--at", "at:p:0:0"]
        literal = ["--change-source=--checks", "--change-revision=--returns"]
        with patch.object(subjects, "run") as run:
            with patch.object(sys, "argv", argv + literal):
                subjects.main()
            parsed = run.call_args.args[0]
            self.assertEqual(parsed.change, ["--checks", "--returns"])
            self.assertFalse(parsed.returns)
            for invalid in (literal[:1], literal[1:], ["--change", "a", "b", *literal]):
                with patch.object(sys, "argv", argv + invalid), self.assertRaisesRegex(SystemExit, "together"):
                    subjects.main()
            run.assert_called_once()

    def report(self, event, rid, source, note, **fields):
        row = dict(receipt=rid, event=event, actor="author", run="one",
                   finding=dict(source=source, note=note, **fields))
        return dict(arrival=row, coverage="none", evaluations=[], open_challenges=[])

    def test_revision_finds_a_handoff_beyond_a_file_hit_without_promoting_it(self):
        sha = "abc01234" * 5
        reports = [self.report(1, "older", "jobs/scan.py", "Named lookup", source_revision="A"),
                   self.report(2, "use", "discussion#2", "Measure returns", source_revision="v1"),
                   self.report(3, "other", "discussion#20", "Another use"),
                   self.report(4, "late", "run", "x"*200 + " " + sha)]
        pub = publication(1, 5, "scope", "discussion#2")
        pub["change"]["evidence"][0].update(revision="v2", passage="Updated conditions")
        args = argparse.Namespace(project="p", at="at:p:1:5", since="at:p:1:5",
                                  expect_destination="verified", work=None, activity_through=None)
        handoffs = [dict(source="discussion#1", revision="v1", passage="jobs/scan.py at abc0123f"),
                    dict(source="discussion#2", revision="v1", passage="Do not copy this: `abc0123`"),
                    dict(source="other", revision="v1", passage=f"not_{sha} or {sha}f")]
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(subjects.Reader, "pages", side_effect=[[pub], reports]*2), \
                patch.object(subjects.Reader, "read") as read:
            plain = subjects.scan(args)
            args.change = ["jobs/scan.py", sha]
            args.handoffs = Path(tmp) / "sources.json"
            args.handoffs.write_text(json.dumps(handoffs), encoding="utf-8")
            result = subjects.scan(args)
            read.assert_not_called()
        change = result.pop("change")
        self.assertEqual(result, plain)
        self.assertEqual(change["handoffs"], [dict(index=1, source="discussion#2", revision="v1",
                                                   mention="abc0123", same_commit=False)])
        self.assertEqual([r["event"] for r in change["records"]], [1, 2, 4, 5])
        older, use, late, amended = change["records"]
        self.assertTrue(older["component"])
        self.assertFalse(use["component"])
        self.assertEqual(use["handoff"], "same revision")
        self.assertEqual(late["mention"], sha)
        self.assertEqual(amended["handoff"], "different or unknown revision")
        self.assertFalse(change["suggestions"])
        self.assertNotIn("Do not copy", json.dumps(result))

    def test_commit_metadata_alone_is_a_clue_not_a_component_match(self):
        sha = "abc01234" * 5
        reports = [self.report(1, "run", "run/1", "Observed", source_revision=sha.upper())]
        pub = publication(1, 2, "scope", "run/2")
        pub["change"]["evidence"][0].update(revision=sha, passage="Limited to returns")
        handoffs = [dict(source="run/3", revision=sha, passage="Same build")]
        leads = subjects.discover("p", "at:p:1:2", None, [pub], reports, [], [])
        change = subjects.change_leads("driver", sha, handoffs, [pub], reports, leads)
        self.assertEqual([r["event"] for r in change["records"]], [1, 2])
        for row in change["records"]:
            self.assertTrue(row["same_commit"])
            self.assertFalse(row["component"])
            self.assertIsNone(row["mention"])
        self.assertTrue(change["handoffs"][0]["same_commit"])

    def test_change_separates_objections_to_a_use_from_the_original_and_replays(self):
        original = "a0000000-1111-4444-8888-000000000000"
        route = f"commonbasis:relevance:v1:{original}:source:driver"
        reports = [self.report(1, original, "run", "Return path was tested at r.2"),
                   self.report(2, "link", route, "Recheck on a coverage change"),
                   self.report(3, "why", "reply", "Same client?", relation={"challenges": "link"}),
                   self.report(4, "other", "reply", "Different claim", relation={"challenges": original}),
                   self.report(5, "nested", "reply", "Different", relation={"corrects": "why"}),
                   self.report(6, "retired", "reply", "Moved", relation={"withdraws": "link"})]

        def at(n):
            leads = subjects.discover("p", f"at:p:0:{n}", None, [], reports[:n], [], [])
            return subjects.change_leads("driver", "r.2", [], [], reports[:n], leads)

        self.assertEqual(at(1)["records"][0]["receipt"], original)
        self.assertFalse(at(1)["suggestions"])
        self.assertEqual(at(6)["suggestions"], [dict(original=original, suggestion="link",
            withdrawn=["link"], replies=["why", "nested", "retired"])])
        self.assertEqual(at(3)["suggestions"], [dict(original=original, suggestion="link",
            withdrawn=[], replies=["why"])])

    def test_incomplete_handoff_cannot_look_like_no_clue(self):
        with self.assertRaisesRegex(ValueError, "handoff needs"):
            subjects.change_leads("driver", "r.2", [dict(source="log", passage="r.2")], [], [], {})


class ProposalTests(unittest.TestCase):
    def setUp(self):
        self.args = argparse.Namespace(client="trusted", backend="local", project="p", at="at:p:0:1",
                                       since=None, work=None, activity_through=None, proposal=1,
                                       expect_destination="verified")
        checks = [dict(id=key, consumer="reader", outcome="Verify " + key, verify="Read the original")
                  for key in ("outside", "maintenance")]
        self.proposal = dict(event=1, stream=1, source="issue", revision="v1", basis="at:p:0:0",
                             receipt="one", actor="account", entry=dict(by="author", reason="Test the handoff",
                             action=dict(kind="proposal", intent="Recover the limits", checks=checks)))
        self.page = dict(format=1, selector={"event": 1}, pin=self.args.at, matched=[1], invalid=[],
                         entries=[self.proposal], streams={"1": dict(proposals=[1], objections={}, adoptions={})},
                         checks={"1": {c["id"]: dict(reports=[], reported=None, reconsider=[]) for c in checks}})
        self.receipts = {"one": dict(event=1, source="issue", revision="v1", basis="at:p:0:0",
                                     withdrawn=False)}

    def assess(self, event, state, replaces=None):
        self.page["entries"].append(dict(event=event, stream=1, source="run", revision=str(event),
            actor="account", receipt=str(event), basis="at:p:0:1",
            entry=dict(by="tester", reason="Checked the log", action=dict(
                kind="assess", proposal=1, check="outside", state=state, next="Check scope", replaces=replaces))))
        self.page["pin"] = f"at:p:0:{event}"
        self.page["checks"]["1"]["outside"] = dict(reports=[event], reported=state, reconsider=[])

    def test_one_guarded_read_for_all_checks_does_not_promote_work(self):
        arrival = dict(event=1, receipt="one", actor="account", run="run", finding=dict(
            source="issue", source_revision="v1", basis="at:p:0:0", note="An ordinary contribution"))
        report = dict(arrival=arrival, coverage="none", open_challenges=[], evaluations=[])
        base = dict(format=1, pin=self.args.at, project="p", next_cursor=None)
        pages = [self.page, dict(base, revisions=[]), dict(base, reports=[report])]
        with tempfile.TemporaryDirectory() as tmp:
            self.args.work = Path(tmp) / "work.json"
            work = dict(source="external", revision="B", question="Can we act?", consequence="Hold the release")
            self.args.work.write_text(json.dumps([work]))
            with patch("subprocess.run", side_effect=[
                    Mock(stdout=json.dumps(page).encode(), stderr=b"", returncode=0) for page in pages]) as cli:
                result = subjects.scan(self.args)
        self.assertEqual(cli.call_args_list[0].args[0], [
            "trusted", "--backend", "local", "--project", "p", "--expect-destination", "verified",
            "workstream", "--event", "1", "--at", self.args.at])
        self.assertTrue(all(c.kwargs["env"]["COMMONBASIS_ACTIVITY"] == "off" for c in cli.call_args_list))
        self.assertEqual([c["command"] for c in result["calls"]], ["workstream", "history", "reports"])
        self.assertEqual(result["candidates"][0]["work"], [work])
        self.assertEqual(result["candidates"][1]["work"], [])
        proposal = result["proposal"]
        self.assertEqual([item["check"] for item in proposal["leads"]], ["outside", "maintenance"])
        self.assertEqual((proposal["actor"], proposal["by"]), ("account", "author"))
        self.assertEqual(proposal["leads"][0]["reasons"], ["no current assessment"])
        self.assertNotIn("consequence", proposal["leads"][0])

    def test_observed_replacement_retains_dispute_without_reopening_it(self):
        self.assess(2, "contradicted")
        self.assess(4, "observed", replaces=2)
        self.page["streams"]["1"]["objections"] = {"2": [3]}
        status = self.page["checks"]["1"]["outside"]
        status["disputed_history"] = [2]
        proposal = subjects.proposal_leads(self.page, 1, self.receipts)
        self.assertEqual([lead["check"] for lead in proposal["leads"]], ["maintenance"])
        self.assertEqual(proposal["checks"]["outside"]["disputed_history"], [2])
        self.assertEqual(proposal["assessments"]["4"]["entry"]["action"]["replaces"], 2)
        self.assertEqual(proposal["objections"], {"2": [3]})
        status["reconsider"] = [{"claim": "scope"}]
        again = subjects.proposal_leads(self.page, 1, self.receipts)
        self.assertEqual(again["leads"][0]["reasons"], ["reader flagged reconsideration"])
        status.update(reports=[2, 4], reported=None, reconsider=[{"disputed": 4}, "multiple_reports"],
                      disputed_history=[])
        contested = subjects.proposal_leads(self.page, 1, self.receipts)
        self.assertIn("competing assessments", contested["leads"][0]["reasons"])

    def test_same_source_and_check_id_do_not_select_a_new_version(self):
        self.assess(2, "deferred")
        self.page["entries"].append(dict(self.proposal, event=3, receipt="other", revision="v2"))
        self.page["streams"]["1"]["proposals"].append(3)
        self.page["checks"]["3"] = {"outside": dict(reports=[], reported=None, reconsider=[])}
        self.page["pin"] = "at:p:0:3"
        proposal = subjects.proposal_leads(self.page, 1, self.receipts)
        self.assertEqual(proposal["versions"], [1, 3])
        self.assertEqual(proposal["revision"], "v1")
        self.assertEqual(proposal["leads"][0]["reasons"], ["reported deferred"])
        self.receipts["one"]["withdrawn"] = True
        withdrawn = subjects.proposal_leads(self.page, 1, self.receipts)
        self.assertTrue(withdrawn["withdrawn"])
        self.assertEqual(withdrawn["leads"], [])
        self.assertIn("outside", withdrawn["checks"])

    def test_missing_or_indirect_proposal_is_not_an_empty_success(self):
        with self.assertRaisesRegex(ValueError, "exact proposal"):
            subjects.proposal_leads(self.page, 2, self.receipts)
        with self.assertRaisesRegex(ValueError, "invalid marked"):
            subjects.proposal_leads(dict(self.page, invalid=[1]), 1, self.receipts)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            subjects.proposal_leads(dict(self.page, checks={"1": {}}), 1, self.receipts)
        for page in (dict(self.page, pin="at:p:0:2"), dict(self.page, pin="at:other:0:1"),
                     dict(self.page, selector={"event": 2}), dict(self.page, selector={"event": True}),
                     dict(self.page, selector={"event": 1, "source": "issue"})):
            with patch("subprocess.run", return_value=Mock(
                    stdout=json.dumps(page).encode(), stderr=b"", returncode=0)):
                with self.assertRaisesRegex(ValueError, "pin or proposal"):
                    subjects.scan(self.args)

    def test_keychain_guard_is_for_store_reads_only_and_project_checks_stay_strict(self):
        self.args.unattended_keychain = True
        reader = subjects.Reader(self.args)
        with patch("subprocess.run") as cli:
            cli.return_value = Mock(returncode=0, stderr=b"", stdout=b'{"format":1,"build":"test"}')
            reader.read("version")
            self.assertEqual(cli.call_args.args[0], ["trusted", "version"])
            for command in ("workstream", "history", "reports", "changes", "activity"):
                cli.return_value.stdout = json.dumps(self.page).encode()
                if command == "workstream":
                    reader.read(command, "--event", "1", "--at", self.args.at)
                else:
                    with self.assertRaisesRegex(ValueError, "unexpected project"):
                        reader.read(command)
                self.assertIn("--unattended-keychain", cli.call_args.args[0])
                self.assertIn("--expect-destination", cli.call_args.args[0])
                self.assertEqual(cli.call_args.kwargs["env"]["COMMONBASIS_ACTIVITY"], "off")

    def test_return_reads_the_same_event_on_standalone_arrival_and_full_fallback(self):
        self.args.returns = True
        self.args.activity_through = 7
        row = dict(event=1, receipt="one", actor="account", run="a",
                   finding=dict(note="check", source="issue", source_revision="v1", basis="at:p:0:0"))
        initial = dict(arrival=row, coverage="none", evaluations=[], open_challenges=[])
        assessment = dict(row, event=2, receipt="2", finding=dict(
            note="Checked", relation=None, source="run", source_revision="2", basis="at:p:0:1"))
        later = dict(initial, arrival=assessment)
        with patch.object(subjects.Reader, "read", side_effect=[
                self.page, dict(build="client"), dict(client_capture=False, tables_visible=True),
                dict(through=7, cleared_through=0, after=0, attempts=[], next_after=None)]), \
                patch.object(subjects.Reader, "pages", side_effect=[[], [initial]]):
            first, previous = subjects.scan_once(self.args)
        self.assess(2, "observed")
        self.args.at = self.page["pin"]
        self.args.activity_through = None
        with patch.object(subjects.Reader, "read", side_effect=[
                self.page, dict(build="client"),
                dict(pin=self.args.at, after=0, through=2, read_through=2, next_cursor=None,
                     events=[dict(r, kind="receipt") for r in (row, assessment)])]) as read:
            reused, _ = subjects.scan_once(self.args, previous, previous.pin)
        self.assertEqual([c.args[0] for c in read.call_args_list], ["workstream", "version", "changes"])
        self.assertEqual(reused.pop("reuse")["mode"], "suffix")
        with patch.object(subjects.Reader, "read", side_effect=[self.page, dict(build="client")]) as read, \
                patch.object(subjects.Reader, "pages", side_effect=[[], [initial, later]]):
            second, _ = subjects.scan_once(self.args, previous)
        read.assert_any_call("workstream", "--event", "1", "--at", "at:p:0:2")
        self.assertEqual(second.pop("reuse")["mode"], "full")
        self.assertEqual(reused, second)
        self.assertEqual(first["activity"]["through"], 7)
        self.assertEqual(second["activity"]["coverage"], "not requested")
        self.assertEqual(len(first["proposal"]["leads"]), 2)
        self.assertEqual([lead["check"] for lead in second["proposal"]["leads"]], ["maintenance"])


class ReturnTests(unittest.TestCase):
    def setUp(self):
        self.args = argparse.Namespace(project="p", at="at:p:0:1", since=None, work=None,
                                       activity_through=None, returns=True, expect_destination="d")
        self.first = dict(receipt="a", actor="author", run="one", event=1,
                          finding=dict(note="first", source="file"))
        self.report = dict(arrival=self.first, coverage="none", evaluations=[], open_challenges=[])
        self.previous = subjects.Previous(self.args.at, "build", [], [self.report])

    def test_quiet_pin_still_reads_work_and_activity_again(self):
        with tempfile.TemporaryDirectory() as temp:
            self.args.work = Path(temp) / "work.json"
            self.args.work.write_text(json.dumps([dict(question="Ready?", consequence="Wait",
                                                       source="file", revision="B")]))
            self.args.activity_through = 11
            with patch.object(subjects.Reader, "read", side_effect=[
                    dict(build="build"),
                    dict(pin=self.args.at, after=0, events=[dict(self.first, kind="receipt")],
                         read_through=1, through=1, next_cursor=None),
                    dict(client_capture=False, tables_visible=True),
                    dict(after=0, through=11, cleared_through=11, attempts=[], next_after=None)]) as read:
                output, state = subjects.scan_once(self.args, self.previous, self.previous.pin)
        self.assertEqual(output["reuse"]["mode"], "suffix")
        self.assertEqual(output["activity"]["cleared_through"], 11)
        self.assertEqual(output["candidates"][0]["work"][0]["question"], "Ready?")
        self.assertEqual(state, self.previous)
        self.assertEqual([c.args[0] for c in read.call_args_list], ["version", "changes", "activity", "activity"])

    def test_later_selection_refreshes_existing_descendants_at_the_new_pin(self):
        reply = dict(self.first, receipt="b", event=2, finding=dict(note="No", relation={"challenges": "a"}))
        nested = dict(self.first, receipt="c", event=3, finding=dict(note="Still?", relation={"corrects": "b"}))
        unrelated = dict(self.first, receipt="other", event=4)
        reports = [dict(self.report, arrival=r) for r in (self.first, reply, nested, unrelated)]
        state = subjects.Previous("at:p:0:4", "build", [], reports)
        self.args.at = "at:p:1:5"
        new = publication(1, 5, "limit", "guide")
        new["change"]["inputs"] = [dict(receipt="a", part="first")]
        reader = subjects.Reader(self.args)
        reader.changes = Mock(return_value=iter([dict(unrelated, kind="receipt"), dict(new, kind="publication")]))
        reader.read = Mock(side_effect=[dict(pin=self.args.at, reports=[dict(r, open_challenges=["limit"])])
                                        for r in reports[:3]])
        history, updated = subjects.update_project(reader, state)
        self.assertEqual(history, [new])
        self.assertEqual([c.args for c in reader.read.call_args_list],
                         [("reports", key, "--at", self.args.at) for key in ("a", "b", "c")])
        self.assertEqual(updated[2]["open_challenges"], ["limit"])
        self.assertFalse(state.reports[2]["open_challenges"])

    def test_uncertain_boundary_rewind_or_incomplete_state_rebuilds_from_store(self):
        replacement = dict(self.first, finding=dict(note="restored"))
        for previous, confirm, build in [
                (self.previous, None, "build"),
                (self.previous, self.previous.pin, "new build"),
                (self.previous, self.previous.pin, "build"),
                (self.previous._replace(reports=[]), self.previous.pin, "build"),
                (self.previous._replace(pin="at:p:0:2", reports=[self.report]*2), "at:p:0:2", "build")]:
            with self.subTest(previous=previous, confirm=confirm, build=build):
                with patch.object(subjects.Reader, "read", return_value=dict(build=build)), \
                        patch.object(subjects.Reader, "changes", return_value=iter([dict(replacement, kind="receipt")])), \
                        patch.object(subjects.Reader, "pages", side_effect=[[], [dict(self.report, arrival=replacement)]]):
                    output, state = subjects.scan_once(self.args, previous, confirm)
                self.assertEqual(output["reuse"]["mode"], "full")
                self.assertTrue(output["reuse"]["reason"])
                self.assertEqual(output["receipts"]["a"]["excerpt"], "restored")
                self.assertEqual(state.reports[0]["arrival"], replacement)

    def test_incomplete_suffix_does_not_advance_or_hide_a_failed_full_read(self):
        self.args.at = "at:p:0:3"
        page = dict(pin=self.args.at, after=0, through=3, read_through=1,
                    events=[dict(self.first, kind="receipt")], next_cursor=None)
        with patch.object(subjects.Reader, "read", side_effect=[dict(build="build"), page]), \
                patch.object(subjects.Reader, "pages", side_effect=ValueError("full read failed")):
            with self.assertRaisesRegex(ValueError, "full read failed"):
                subjects.scan_once(self.args, self.previous, self.previous.pin)
        self.assertEqual(self.previous.reports, [self.report])

    def test_changes_cursor_keeps_the_pin_and_event_sequence(self):
        self.args.at = "at:p:0:4"
        rows = [dict(self.first, event=n, receipt=rid) for n, rid in enumerate("abcd", 1)]
        reports = [dict(self.report, arrival=row) for row in rows]
        cursor = "changes:0:2:at:p:0:4"
        for case in ("complete", "different pin", "missing event"):
            with self.subTest(case=case):
                events = [dict(row, kind="receipt") for row in rows]
                first = dict(pin=self.args.at, after=0, through=4, read_through=2,
                             events=events[:2], next_cursor=cursor)
                second = dict(pin="at:p:0:5" if case == "different pin" else self.args.at,
                              after=2, through=4, read_through=4, next_cursor=None,
                              events=events[3:] if case == "missing event" else events[2:])
                responses = [dict(build="build"), first, second]
                responses.extend(dict(pin=self.args.at, reports=[r]) for r in reports[1:])
                with patch.object(subjects.Reader, "read", side_effect=responses) as read, \
                        patch.object(subjects.Reader, "pages", side_effect=[[], reports]) as pages:
                    output, state = subjects.scan_once(self.args, self.previous, self.previous.pin)
                self.assertEqual(read.call_args_list[2].args, ("changes", "--limit", "500", "--cursor", cursor))
                self.assertEqual(state.reports, reports)
                if case == "complete":
                    self.assertEqual(output["reuse"]["mode"], "suffix")
                    pages.assert_not_called()
                else:
                    self.assertEqual(output["reuse"]["mode"], "full")
                    self.assertEqual([c.args[0] for c in pages.call_args_list], ["history", "reports"])

    def test_standalone_arrivals_do_not_hide_a_withdrawal_or_force_a_full_scan(self):
        roots = [dict(self.first, event=i, receipt=f"note-{i}",
                      finding=dict(note="Pending", source="updates", relation=None))
                 for i in range(2, 12)]
        withdrawal = dict(self.first, event=12, receipt="reply",
                          finding=dict(note="Do not rely on this", relation={"withdraws": "a"}))
        self.args.at = "at:p:0:12"
        changes = [dict(r, kind="receipt") for r in [self.first, *roots, withdrawal]]
        full = [dict(self.report, arrival=r) for r in [self.first, *roots, withdrawal]]
        with patch.object(subjects.Reader, "changes", return_value=iter(changes)), \
                patch.object(subjects.Reader, "read", side_effect=[
                    dict(build="build"), dict(pin=self.args.at, reports=[full[-1]])]) as read:
            result, state = subjects.scan_once(self.args, self.previous, self.previous.pin)
        self.assertEqual(state.reports, full)
        self.assertEqual(read.call_args_list[-1].args, ("reports", "reply", "--at", self.args.at))
        self.assertEqual(result["reuse"]["mode"], "suffix")
        self.assertTrue(result["receipts"]["a"]["withdrawn"])
        self.assertEqual(self.previous.reports, [self.report])

    def test_new_root_selected_on_next_page_uses_native_judgment(self):
        root = dict(self.first, event=2, receipt="new", finding=dict(note="A and B", relation=None))
        selected = dict(receipt="new", part="A", disposition="incorporated", reason="Only A")
        review = publication(1, 3, "limit", "file")
        review["change"]["inputs"] = [selected]
        judgment = dict(arrival=root, coverage="partial", open_challenges=[],
                        evaluations=[dict(selected, revision=1, claim="limit")])
        self.args.at = "at:p:1:3"
        with patch.object(subjects.Reader, "read", side_effect=[
                dict(build="build"),
                dict(pin=self.args.at, after=0, through=3, read_through=2, next_cursor="next",
                     events=[dict(self.first, kind="receipt"), dict(root, kind="receipt")]),
                dict(pin=self.args.at, after=2, through=3, read_through=3, next_cursor=None,
                     events=[dict(review, kind="publication")]),
                dict(pin=self.args.at, reports=[judgment])]) as read:
            result, state = subjects.scan_once(self.args, self.previous, self.previous.pin)
        self.assertEqual(read.call_args_list[-1].args, ("reports", "new", "--at", self.args.at))
        self.assertEqual(state.reports[-1], judgment)
        self.assertEqual(result["receipts"]["new"]["coverage"], "partial")
        self.assertEqual(result["receipts"]["new"]["evaluations"][0]["part"], "A")

    def test_many_replies_fall_back_before_individual_lookups(self):
        changes = [dict(self.first, kind="receipt")]
        reports = [self.report]
        for i in range(2, subjects.MAX_REFRESH + 3):
            row = dict(self.first, event=i, receipt=str(i),
                       finding=dict(note="Open", relation={"challenges": "a"}))
            changes.append(dict(row, kind="receipt"))
            reports.append(dict(self.report, arrival=row))
        self.args.at = f"at:p:0:{len(reports)}"
        with patch.object(subjects.Reader, "read", return_value=dict(build="build")) as read, \
                patch.object(subjects.Reader, "changes", return_value=iter(changes)), \
                patch.object(subjects.Reader, "pages", side_effect=[[], reports]):
            output, _ = subjects.scan_once(self.args, self.previous, self.previous.pin)
        self.assertEqual(output["reuse"], dict(mode="full", reason="broad report refresh"))
        self.assertEqual(len(output["receipts"]), len(reports))
        read.assert_called_once_with("version")


QUESTION = "Who can integrate the combined change after clearance?"
SOURCE = "work/packaging"
SUBJECT = "subject-assembly"


def exercise(exe, home, compare=0):
    """Never use a caller's store. Only this explicit fixture driver writes."""
    home.mkdir(mode=0o700)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("COMMONBASIS_", "SIMPLEX_", "CODEX_"))}
    env.update(SIMPLEX_HOME=str(home), SIMPLEX_BACKEND="local", COMMONBASIS_ACTIVITY="off")
    guard = []
    cost = defaultdict(list)

    def run(*args, phase="setup", capture=False):
        settings = env.copy()
        if capture:
            del settings["COMMONBASIS_ACTIVITY"]
        start = time.perf_counter()
        p = subprocess.run([exe, *guard, *args], cwd=home, env=settings, capture_output=True,
                           timeout=60, check=True)
        cost[phase].append((len(p.stdout), (time.perf_counter()-start)*1000))
        assert b"activity unavailable" not in p.stderr
        return json.loads(p.stdout)

    project = run("project", "create", "handoff")["id"]
    dest = run("--project", project, "destination")["destination"]
    guard.extend(["--project", project, "--expect-destination", dest])
    revision = 0

    def note(text, source, *extra):
        return run("note", text, "--source", source, *extra)["receipt"]

    def review(key, text, scope, receipt, source, *, links=(), phase="setup"):
        nonlocal revision
        subject = key == SUBJECT
        claim = dict(id=key, text=text, scope=scope, kind="observation" if subject else "decision",
                     links=links, alternatives=["Separate the guide from the executable change."])
        change = dict(project=project, base=revision, claim=claim,
                      inputs=[dict(receipt=receipt, disposition="incorporated", reason=scope)],
                      evidence=[dict(source=source, revision=str(revision+1), passage=text, sha256="auto")],
                      reason="Keep the request and applicable scope together.", holds=scope,
                      unknown="The primary instruction is outside the project.",
                      next="Confirm the applicable instruction with the owner before acting.")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "change.json"
            path.write_text(json.dumps(change), encoding="utf-8")
            digest = run("preview", path, phase=phase)["digest"]
            pub = run("publish", path, "--digest", digest, phase=phase)
        revision = pub["revision"]
        return revision

    def pin():
        return run("changes", "--limit", "1", phase="maintenance")["pin"]

    def scan(at, *options):
        args = ["--client", exe, "--backend", "local", *guard, "--at", at, *options]
        data = json.loads(subprocess.check_output(
            [sys.executable, "-B", Path(subjects.__file__).resolve(), *args],
            cwd=home, env=env, timeout=60))
        cost["scans"].extend((call["bytes"], call["ms"]) for call in data["calls"])
        return data

    first = note("Proceed with request A for the guide.", SOURCE)
    review("delegation", "The editor can integrate the guide after clearance.",
           "Guide alone; request A.", first, "instructions")
    separate = note("Check both packages.", "run/1")
    review("packaging", "Check the combined package.", "A check, not authorization.",
           separate, SOURCE)
    before = pin()
    work = [dict(question=QUESTION, source=SOURCE, revision="B", terms=["integrate"],
                 consequence="The next operator must choose between proceeding and escalating.")]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "work.json"
        path.write_text(json.dumps(work), encoding="utf-8")
        candidate = scan(before, "--work", path)["candidates"][0]
    assert candidate["work"] == work and "effort" not in candidate
    targets = {link["target"]: link for link in candidate["mentions"]}
    assert targets["delegation"]["revision"] == 1 and targets["packaging"]["revision"] == 2
    # The operator chooses the ID and reasons; the scanner cannot publish.
    suggestion = run("relate", first, "Check the original scope of request A.",
                     "--topic", SUBJECT, "--basis", before, phase="maintenance")["receipt"]
    pending = scan(pin())
    assert not pending["subjects"]
    assert any(c["anchor"] == {"topic": SUBJECT} for c in pending["candidates"])
    authority = dict(targets["delegation"], reason="Compare request A with the proposed handoff.")
    package = dict(targets["packaging"], reason="Preserve the original package check for comparison.")
    review(SUBJECT, QUESTION, "Compare the guide-only instruction with the proposed combination.",
           suggestion, "index/assembly", links=[authority, package], phase="maintenance")
    if compare:
        return compare_returns(exe, home, guard, env, run, pin, note, review, first, suggestion, compare, cost)
    original = pin()
    for _ in range(12):
        run("--operation-id", "retry", "find", "unrelated search", "--at", original,
            capture=True, phase="simulated retries")
    amendment = note("Request B: the combined change needs the release owner.", "instructions")
    amended = review("delegation", "Only the release owner can integrate the combined change.",
                     "Request B, after clearance.", amendment, "instructions")
    later = note("Also exercise another platform.", "run/2")
    review("packaging", "Repeat the package check on two platforms.", "Verification only.",
           later, SOURCE)
    late = note("Done for request A only.", "reply/A", "--corroborates", first)
    objection = note("Does request B cover this tool version?", "objection", "--challenges", amendment)
    changed = scan(pin(), "--since", original, "--activity-through", "12")
    assert all(link["changed"] for link in changed["subjects"][SUBJECT]["links"])
    assert changed["reviewed"]["delegation"]["open_objections"] == [objection]
    assert changed["receipts"][late]["relation"] == {"corroborates": first}
    assert any("changed association" in item["signals"] for item in changed["candidates"])
    retry, = [c for c in changed["candidates"] if "effort" in c]
    assert retry["effort"]["attempts"] == 12
    replacement = dict(authority, revision=amended, reason="Request B changes the scope; verify the objection.")
    review(SUBJECT, QUESTION, "Use the amended scope; retain the package link as a historical example.",
           amendment, "index/assembly", links=[replacement, package], phase="maintenance")
    end = pin()
    final = scan(end)
    links = final["subjects"][SUBJECT]["links"]
    assert [link["changed"] for link in links] == [False, True]
    assert links[0]["open_objections"] == [objection]
    assert run("activity", phase="capture check")["through"] == 12

    def returning(at, phase):
        def read(*args):
            return run(*args, "--at", at, phase=phase)

        found, = read("find", QUESTION)["ids"]
        trace = read("trace", found)
        selected = read("context", "--source", SOURCE, "--explain")
        assert selected["reviewed_ids"] == ["packaging"]
        assert selected["explanation"]["tracked_inputs"][first]["selected_at"]["delegation"] == 1
        thread = read("context", "--receipt", first)
        if at == end:
            assert late in [n["arrival"]["receipt"] for n in thread["notes"]]
            assert trace["records"]["delegation"]["challenges"][0]["receipt"] == objection
            assert trace["outgoing"][1]["target_changed"]
        else:
            assert not trace["records"]["delegation"]["challenges"]
            assert all(not route["target_changed"] for route in trace["outgoing"])

    returning(original, "earlier return")
    returning(end, "later return")
    print(json.dumps({phase: dict(calls=len(rows), bytes=sum(b for b, _ in rows),
                                  ms=round(sum(ms for _, ms in rows), 1))
                      for phase, rows in cost.items()}), file=sys.stderr)
    print(json.dumps(dict(home=str(home), backend="local", project=project, destination=dest,
                          question=QUESTION, source=SOURCE, earlier=original, later=end)))


def add_noise(home, project, count):
    # As in tests/discover_cost.py, bulk-load only unrelated synthetic notes.
    with closing(sqlite3.connect(home / "simplex.sqlite")) as db, db:
        offset, = db.execute("SELECT last_event FROM simplex_project").fetchone()
        db.executemany(
            """INSERT INTO simplex_receipt(project_id,id,event,actor,request_id,run_id,
               client_build,finding,received_under) VALUES(?,?,?,'fixture',?,'seed','seed',?,3)""",
            ((project, str(uuid.uuid4()), offset+i+1, str(uuid.uuid4()),
              json.dumps(dict(note="Unrelated report", source=f"input/{i}"))) for i in range(count)))
        db.execute("UPDATE simplex_project SET last_event=?", (offset+count,))


def measure_state(args, env):
    # Keep tracing overhead out of the timed comparison. Drop the result
    # before sampling: only project inputs should survive between requests.
    with patch.dict(os.environ, env, clear=True):
        tracemalloc.start()
        try:
            result, state = subjects.scan_once(args)
            calls = len(result["calls"])
            del result
            gc.collect()
            retained, peak = tracemalloc.get_traced_memory()
            print(json.dumps(dict(case="separate memory probe", calls=calls,
                                  project_rows=len(state.reports)+len(state.history),
                                  traced_bytes=retained, peak_bytes=peak)), flush=True)
        finally:
            tracemalloc.stop()


def compare_returns(exe, home, guard, env, run, pin, note, review, first, suggestion, count, cost):
    """Compare complete outputs, including ranking and historical evaluations."""
    start = time.perf_counter()
    add_noise(home, guard[1], count)
    for i in range(12):
        run("--operation-id", "retry", "find", "unrelated search", capture=True)
    activity = run("activity", "--limit", "1")
    cutoff = activity["through"]
    before = pin()
    print(json.dumps(dict(case="seed", reports=count, activity=cutoff,
                          ms=round((time.perf_counter()-start)*1000))), flush=True)
    path = home / "work.json"
    path.write_text(json.dumps([dict(source=SOURCE, revision="B", question=QUESTION,
                                      consequence="Confirm the scope before the handoff.")]), encoding="utf-8")
    cmd = [sys.executable, "-B", Path(subjects.__file__).resolve(), "--client", exe,
           "--backend", "local", *guard, "--work", path]
    totals = {method: dict(calls=0, cli_bytes=0, ms=0) for method in ("return", "full")}

    def measure(label, method, calls, size, elapsed, **extra):
        row = dict(calls=calls, cli_bytes=size, ms=round(elapsed, 1))
        for key, amount in row.items():
            totals[method][key] += amount
        print(json.dumps(dict(case=f"{label} {method}", **row, **extra)), flush=True)

    def record(label, method, raw, started):
        elapsed = (time.perf_counter()-started)*1000
        data = json.loads(raw)
        calls = data.pop("calls")
        reuse = data.pop("reuse", {})
        measure(label, method, len(calls), sum(c["bytes"] for c in calls), elapsed,
                stdout=len(raw), mode=reuse.get("mode", "full"), reason=reuse.get("reason"),
                pin=data["pin"], since=data["since"], activity_through=data["activity"]["through"],
                cleared_through=data["activity"]["cleared_through"])
        return data, reuse

    def follow(data, method):
        started = time.perf_counter()
        at = data["pin"]
        lead, = data["candidates"][0]["existing_subjects"]
        trace = run("trace", lead, "--at", at, phase=method)
        revision = trace["outgoing"][0]["link"]["revision"]
        old = run("history", "--after-revision", str(revision-1), "--limit", "1", "--at", at, phase=method)
        receipt = old["revisions"][0]["change"]["inputs"][0]["receipt"]
        assert receipt == first
        evidence = run("context", "--receipt", receipt, "--at", at, phase=method)
        measure("follow-up", method, len(cost[method]), sum(n for n, _ in cost[method]),
                (time.perf_counter()-started)*1000, pin=at)
        return evidence["notes"]

    started = time.perf_counter()
    with subprocess.Popen([*cmd, "--returns", "--at", before, "--since", before,
                           "--activity-through", str(cutoff)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, env=env, cwd=home) as proc:
        initial, _ = record("setup", "return", proc.stdout.readline(), started)
        previous = before

        def fresh(label, at, end):
            started = time.perf_counter()
            raw = subprocess.check_output([*cmd, "--at", at, "--since", before,
                                           "--activity-through", str(end)], env=env, cwd=home, timeout=180)
            return record(label, "full", raw, started)[0]

        def pair(label, at, end, mode="suffix", confirm=True, follow_to=None):
            nonlocal previous
            query = dict(at=at, since=before, activity_through=end)
            if confirm:
                query["append_only_from"] = previous
            started = time.perf_counter()
            proc.stdin.write(json.dumps(query).encode()+b"\n")
            proc.stdin.flush()
            incremental, reuse = record(label, "return", proc.stdout.readline(), started)
            full = fresh(label, at, end)
            assert reuse["mode"] == mode and incremental == full, label
            if follow_to:
                notes = follow(incremental, "return")
                assert notes == follow(full, "full")
                assert any(n["arrival"]["receipt"] == follow_to for n in notes)
            previous = at
            return full

        assert fresh("setup", before, cutoff) == initial
        assert pair("quiet", before, cutoff) == initial
        amendment = note("Combined handoff requires a different owner.", "instructions")
        review("delegation", "Verify the release owner for request B.", "Combined change.",
               amendment, "instructions")
        result = pair("amendment", pin(), cutoff)
        assert [link["changed"] for link in result["subjects"][SUBJECT]["links"]] == [True, False]
        assert result["receipts"][first]["evaluations"][0]["revision"] == 1
        del result
        pending = [note("Unreviewed handoff note", f"handoff/{i}") for i in range(10)]
        objection = note("Does the earlier scope apply?", "question", "--challenges", first)
        note("Do not use this route.", "withdrawal", "--withdraws", suggestion)
        end = pin()
        run("activity", "record", activity["attempts"][0]["id"], "--kind", "received", "--source", "check")
        latest = run("activity", "--limit", "1")
        assert latest["attempts"][0]["statements"]
        last = latest["through"]
        final = pair("objection", end, last, follow_to=objection)
        assert all(final["receipts"][rid]["coverage"] == "none" for rid in pending)
        assert objection in final["reviewed"]["delegation"]["open_objections"]
        assert final["subjects"][SUBJECT]["suggestions"][0]["withdrawn"] == [suggestion]
        assert run("activity")["through"] == last
        del final
        review("delegation", "Keep the limit on combined work.", "Resolve the question.", objection, "review")
        judged = pair("judgment", pin(), last)
        assert not judged["reviewed"]["delegation"]["open_objections"]
        assert judged["receipts"][objection]["evaluations"][0]["revision"] == 5
        assert pair("rewind", before, cutoff, mode="full") == initial
        del initial
        run("activity", "clear", "--through", str(last))
        cleared = pair("clear", pin(), last)
        assert cleared["activity"]["cleared_through"] == last and not cleared["activity"]["attempts"]
        # Model a restore that changes an earlier input without moving either
        # cutoff. The operator cannot assert continuity after a restore.
        with closing(sqlite3.connect(home / "simplex.sqlite")) as db, db:
            db.execute("UPDATE simplex_receipt SET finding=? WHERE id=?",
                       (json.dumps(dict(note="Restored content", source="restored")), first))
        restored = pair("restore", pin(), last, mode="full", confirm=False)
        assert restored["receipts"][first]["excerpt"] == "Restored content"
        proc.stdin.close()
        assert proc.wait(timeout=30) == 0
    for method, total in totals.items():
        total["ms"] = round(total["ms"], 1)
        print(json.dumps(dict(case=f"total {method}", **total)), flush=True)
    measure_state(argparse.Namespace(client=exe, backend="local", project=guard[1],
                                    expect_destination=guard[3], at=before, since=before,
                                    activity_through=None, work=path, returns=True), env)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--compare":
        if not __debug__ or len(sys.argv) != 4 or int(sys.argv[3]) < 1:
            sys.exit("Use Python assertions and --compare CLIENT UNRELATED_COUNT")
        with tempfile.TemporaryDirectory() as tmp:
            exercise(Path(sys.argv[2]).resolve(strict=True), Path(tmp) / "benchmark", int(sys.argv[3]))
    elif len(sys.argv) > 1 and sys.argv[1] == "--example":
        if not __debug__ or len(sys.argv) != 4:
            sys.exit("Use Python assertions and --example CLIENT NEW_HOME")
        exercise(Path(sys.argv[2]).resolve(strict=True), Path(sys.argv[3]).absolute())
    else:
        unittest.main()
