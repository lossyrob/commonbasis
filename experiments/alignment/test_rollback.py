"""The expected answers are taken from the source-only walkthrough in rollback.md."""
import unittest

import rollback


class Rollback(unittest.TestCase):
    def setUp(self):
        self.notes = rollback.excerpts()
        self.stages = list(rollback.snapshots(self.notes))

    def test_every_answer_and_action_including_the_quiet_edit(self):
        earlier = {"7 → 7": "R77", "8 → 8": "R88", "8 → 7": None}
        later = {**earlier, "8 → 7": "R87"}
        self.assertEqual([rollback.assess(*docs) for docs in self.stages], [
            (earlier, "Arrange the 8 → 7 test."),
            (earlier, "Find and check the claimed result before repeating the test."),
            (later, "No more testing needed for this check."),
            (later, "No more testing needed for this check."),
        ])

    def test_result_in_ticket_alone_is_still_a_lead(self):
        release, ticket, report = self.stages[1]
        self.assertEqual(rollback.assess(release, ticket + "\n" + self.notes[4], report),
                         rollback.assess(release, ticket, report))

    def test_report_must_match_both_builds_file_content_and_outcome(self):
        release, ticket, report = self.stages[1]
        for original, replacement in (
            ("8 saved", "7 saved"), ("7 reopened", "8 reopened"),
            ("Harbor.note", "Bay.note"), ("and headings ", ""), ("PASS.", "FAIL."),
        ):
            with self.subTest(replacement=replacement):
                changed = self.notes[4].replace(original, replacement)
                checks, action = rollback.assess(release, ticket, report + "\n" + changed)
                self.assertEqual(checks, {"7 → 7": "R77", "8 → 8": "R88", "8 → 7": None})
                self.assertEqual(action, rollback.REVIEW)

    def test_relocated_result_with_a_paragraph_break(self):
        release, ticket, report = self.stages[2]
        moved = self.notes[4].replace(" Build 7", "\n\n  Build 7") + "\n" + self.notes[2]
        self.assertEqual(rollback.assess(release, ticket, moved),
                         rollback.assess(release, ticket, report))

    def test_changed_scope_stops_the_demo(self):
        release, ticket, report = self.stages[3]
        with self.assertRaises(ValueError):
            rollback.assess(release.replace("build 7", "build 6"), ticket, report)

    def test_offline_demo_carries_the_same_sources_and_results(self):
        results = [rollback.assess(*docs) for docs in self.stages]
        self.assertEqual(rollback.render(self.notes, results),
                         rollback.DEMO.read_text(encoding="utf-8"))
