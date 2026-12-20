"""Check the recorded handoff offline. Live SQLite runs require the pinned clients."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import project
from reconciliation.handoff import (RECORDS, check_view, compare, digest, expected_finding,
                                    load_records)
from reconciliation.upgrade import Client, COMMITS, preserves


class HandoffTests(unittest.TestCase):
    def test_review_is_neither_the_submission_nor_the_later_decision(self):
        events, (original, reviewed, decided), files, ref = load_records()
        receipt = events[2]["finding"]
        self.assertEqual([len(data) for data in (original, reviewed, decided)], [5128, 9275, 13050])
        self.assertEqual(original, files[3])
        self.assertEqual(compare(reviewed, receipt, ref), {
            "matches_submission": False, "matches_review": True, "quotation_present": True})
        self.assertEqual(compare(decided, receipt, ref), {
            "matches_submission": False, "matches_review": False, "quotation_present": True})
        self.assertNotIn(b"## Planning owner decision", reviewed)
        self.assertIn(b"## Planning owner decision", decided)
        self.assertEqual(digest((RECORDS / "ordinary.txt").read_bytes()),
                         "c8e0cc561307ff6819883f0665bbbcb81e81ec9b937c9277dea9416c8ff54f0c")

    def test_owner_action_falls_outside_the_reviewed_section(self):
        _, (_, reviewed, decided), _, _ = load_records()

        def changed(ref):
            def stamp(data):
                return project.fingerprint(Path("."), ref, read=lambda _: data.decode())

            prior, after = stamp(reviewed), stamp(decided)
            self.assertIsNotNone(prior)
            self.assertIsNotNone(after)
            return prior != after

        self.assertTrue(changed("validation.md"))
        self.assertFalse(changed("validation.md#maintenance-review-for-the-0009-utc-decision"))

    def test_changed_bytes_are_only_a_reason_to_look(self):
        events, (_, reviewed, decided), _, ref = load_records()
        receipt = events[2]["finding"]
        self.assertEqual(compare(reviewed + b"\n", receipt, ref), compare(decided, receipt, ref))

    def test_owner_action_arrives_after_the_reviewed_request(self):
        events, _, _, _ = load_records()
        prior, current = (events[n - 1]["change"] for n in (6, 9))
        self.assertEqual(prior["claim"], current["claim"])
        self.assertEqual((prior["base"], current["base"]), (1, 2))
        self.assertIn("00:09", prior["next"])
        self.assertIn("3 to 4", current["next"])
        self.assertEqual(events[6]["finding"]["basis"], [2, 6])
        self.assertIn(7, [i["receipt"] for i in current["inputs"]])

    def test_unrelated_note_at_same_event_cannot_pass_as_the_owner_decision(self):
        events, _, _, _ = load_records()
        finding = expected_finding(events[6]["finding"], {6: {"revision": 2, "pin": "prior"}})
        self.assertEqual(finding["basis"], "prior")
        self.assertEqual(finding["evidence"],
                         {"retained": False, "sha256": finding["source_revision"]})
        original = {"receipt": "owner", "event": 7, "finding": deepcopy(finding)}
        view = {"next_cursor": None, "claims": {}, "threads": [{"original": original, "replies": []}]}
        check_view(view, {7: "owner"}, {7: finding}, {})
        original["finding"]["note"] = "Unrelated report"
        with self.assertRaisesRegex(ValueError, "submitted findings"):
            check_view(view, {7: "owner"}, {7: finding}, {})

    def test_separate_decision_links_to_the_tested_candidate(self):
        events, _, files, _ = load_records()
        decision, plan = [e["change"] for e in events[10:]]
        self.assertEqual(decision["claim"]["kind"], "decision")
        self.assertEqual(plan["claim"]["text"], events[1]["change"]["claim"]["text"])
        link, = plan["claim"]["links"]
        self.assertEqual((link["target"], link["revision"], link["kind"]),
                         (decision["claim"]["id"], 4, "depends_on"))
        self.assertIn(COMMITS[4].encode(), files[10])
        for excerpt in decision["evidence"]:
            self.assertIn(excerpt["passage"].encode(), files[10])

    def test_changed_history_cannot_approve_its_own_new_answer(self):
        with TemporaryDirectory() as tmp:
            altered = json.loads((RECORDS / "history.json").read_bytes())
            altered[5]["change"]["next"] = "Already approved."
            (Path(tmp) / "history.json").write_text(json.dumps(altered), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unexpected event archive"):
                load_records(Path(tmp))

    def test_history_comparison_allows_added_fields_but_preserves_types_and_order(self):
        before = {"events": [1, 2], "more": False}
        preserves(before, dict(before, extra=1), "snapshot")
        for wrong in (dict(before, more=0), dict(before, events=[2, 1]), {"events": [1, 2]}):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                preserves(before, wrong, "snapshot")

    def test_matching_schema_and_file_digest_do_not_prove_the_expected_revision(self):
        with TemporaryDirectory() as tmp:
            app = Path(tmp) / "client"
            app.write_bytes(b"test fixture")
            c = Client(app, Path(tmp) / "local")
            fields = dict(commit=COMMITS[3], tree="clean", schema=4, build=c.build)
            with patch.object(c, "run", return_value=fields), patch("builtins.print"):
                with self.assertRaisesRegex(ValueError, "commit"):
                    c.identify(4)
            app.write_bytes(b"other fixture")
            with self.assertRaisesRegex(ValueError, "executable changed"):
                c.run("version")
