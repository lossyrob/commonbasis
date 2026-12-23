from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from loop import check_discussion, compare, discussion_thread, main, render, schedule


class DiscussionTests(unittest.TestCase):
    def setUp(self):
        self.replies = dict(totalCount=1, nodes=[dict(url="reply", updatedAt="2")])
        parent = dict(url="parent", updatedAt="1", replies=self.replies)
        self.thread = dict(url="root", createdAt="0", lastEditedAt=None,
                           comments=dict(totalCount=1, nodes=[parent]))
        self.seen = dict(root="0", parent="1", reply="2")

    def test_renamed_discussion_preserves_review_and_reports_real_changes_once(self):
        old = "https://github.com/lossyrob/simplex/discussions/1"
        new = old.replace("/simplex/", "/commonbasis/")
        parent, reply = "#discussioncomment-11", "#discussioncomment-12"
        seen = {old: "0", old + parent: "1", old + reply: "2"}
        self.thread["url"] = new
        self.thread["comments"]["nodes"][0]["url"] = new + parent
        self.replies["nodes"][0]["url"] = new + reply
        with redirect_stdout(StringIO()):
            check_discussion(seen, self.thread)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check_discussion({**seen, new: "0"}, self.thread)
        self.replies["nodes"][0]["updatedAt"] = "3"
        with self.assertRaises(ValueError) as error:
            check_discussion(seen, self.thread)
        self.assertEqual(str(error.exception).splitlines()[1:], [
            f"Updated {new}{reply} 3", f"Parent of {new}{reply} is {new}{parent}"])
        self.replies["nodes"][0]["url"] = new.replace("commonbasis", "commonbasis2") + reply
        with self.assertRaisesRegex(ValueError, "New .*commonbasis2.*\nNo longer visible .*simplex"):
            check_discussion(seen, self.thread)

    def test_live_discussion_requires_expected_repository_and_topic(self):
        for name in ("lossyrob/simplex", "lossyrob/commonbasis"):
            topic = dict(url=f"https://github.com/{name}/discussions/1")
            repo = dict(nameWithOwner=name, discussion=topic)
            result = dict(data=dict(repository=repo))
            self.assertEqual(discussion_thread(result), topic)
            for bad in (dict(data=None), dict(result, errors=["partial"]),
                        dict(data=dict(repository=dict(repo, nameWithOwner="other/simplex"))),
                        dict(data=dict(repository=dict(repo, discussion=dict(url=topic["url"] + "0"))))):
                with self.assertRaises(ValueError):
                    discussion_thread(bad)

    def test_recheck_does_not_acknowledge_an_edited_or_new_nested_reply(self):
        with redirect_stdout(StringIO()):
            check_discussion(self.seen, self.thread)
        self.replies["nodes"][0]["updatedAt"] = "3"
        self.replies["nodes"].append(dict(url="later", updatedAt="4"))
        self.replies["totalCount"] += 1
        for _ in range(2):
            with self.assertRaisesRegex(ValueError, "Updated reply 3\nNew later 4"):
                check_discussion(self.seen, self.thread)
        self.assertEqual(self.seen, dict(root="0", parent="1", reply="2"))

    def test_edited_topic_and_disappeared_reply_need_review(self):
        self.thread["lastEditedAt"] = "3"
        self.replies.update(totalCount=0, nodes=[])
        with self.assertRaisesRegex(ValueError, "Updated root 3\nNo longer visible reply"):
            check_discussion(self.seen, self.thread)

    def test_changed_replies_keep_their_own_parent_without_reopening_it(self):
        self.replies["nodes"][0]["updatedAt"] = "3"
        replies = dict(totalCount=1, nodes=[dict(url="second", updatedAt="4")])
        self.thread["comments"]["nodes"].append(dict(url="other", updatedAt="2", replies=replies))
        self.thread["comments"]["totalCount"] += 1
        self.seen["other"] = "2"
        with self.assertRaises(ValueError) as error:
            check_discussion(self.seen, self.thread)
        self.assertEqual(str(error.exception).splitlines()[1:], [
            "Updated reply 3", "New second 4", "Parent of reply is parent", "Parent of second is other"])

    def test_bad_rows_cannot_mask_an_incomplete_page_with_a_matching_count(self):
        self.replies["totalCount"] += 1
        for extra in [None, {}, dict(url="reply", updatedAt="2"), dict(url="parent", updatedAt="1"),
                      dict(url="", updatedAt="3"), dict(url="extra", updatedAt=None)]:
            self.replies["nodes"][1:] = [extra]
            with self.assertRaisesRegex(ValueError, "Incomplete discussion"):
                check_discussion(self.seen, self.thread)

    def test_partial_result_never_signals_a_clean_check(self):
        for page in [self.replies, self.thread["comments"]]:
            page["totalCount"] += 1
            with self.assertRaisesRegex(ValueError, "Incomplete discussion"):
                check_discussion(self.seen, self.thread)
            page["totalCount"] -= 1


def task(key, **kwargs):
    return dict(id=key, title="Test " + key, source="source.md", finish="Check " + key, **kwargs)


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.report = dict(passages=[], untriaged=[])
        self.work = dict(turn=1, limit=1, scope=["initial"], next_limit=2, items=[
            task("initial", evidence="result.md"), task("a", after=["initial"]),
            task("b", after=["a"]), task("c"), task("d"),
            task("decision", wait="Ask Rob", after=["a"]), task("ship", after=["decision"])])

    def test_checkout_can_use_crlf_but_writer_must_preserve_utf8_and_lf(self):
        with tempfile.TemporaryDirectory() as tmp:
            reference = Path(tmp) / "example"
            reference.write_bytes("Yes → open\r\n".encode())
            compare("Yes → open\n".encode(), reference)
            for changed in (b"Yes ? open\n", b"Yes \x97 open\n", reference.read_bytes()):
                with self.assertRaises(ValueError):
                    compare(changed, reference)

    def test_evidence_takes_priority_without_consuming_the_plan(self):
        original = deepcopy(self.work)
        self.report["untriaged"].append("new")
        self.assertIn("pending receipts", render(self.work, self.report)[0])
        self.report["passages"].append(dict(claim="summary", state="review",
                                            reason="Reassess", challenges={"new": "old"}))
        for _ in range(2):
            action, active = render(self.work, self.report)
            self.assertTrue(active)
            proposal, forecast = action.split("## If the pause were lifted")
            self.assertIn("summary (new challenges old)", proposal)
            self.assertNotIn("Test a", proposal)
            self.assertIn("Test a", forecast)
        self.assertEqual(self.work, original)

    def test_projection_respects_priority_dependencies_and_authority(self):
        original = deepcopy(self.work)
        _, waves, waiting = schedule(self.work)
        self.assertEqual(waves, [["a", "c"], ["b", "d"]])
        self.assertEqual(waiting, ["decision", "ship"])
        report, active = render(self.work, self.report)
        self.assertTrue(active)
        proposal, forecast = report.split("## If the pause were lifted")
        self.assertIn("Check a", proposal)
        self.assertIn("Check c", proposal)
        self.assertNotIn("Test b", proposal)
        self.assertIn("3 ready now", forecast)
        self.assertIn("Ask Rob", forecast)
        self.assertEqual(self.work, original)

    def test_changing_width_never_starts_a_dependency_in_the_same_wave(self):
        self.work["next_limit"] = 1
        self.assertEqual(schedule(self.work)[1], [["a"], ["b"], ["c"], ["d"]])
        self.work["next_limit"] = 10
        self.assertEqual(schedule(self.work)[1], [["a", "c", "d"], ["b"]])

    def test_blocked_slot_stays_accounted_for_and_keeps_dependents_waiting(self):
        self.work.update(limit=2, scope=["initial", "c"])
        self.work["items"][3]["wait"] = "Need observation"
        self.work["items"][4]["after"] = ["c"]
        _, waves, waiting = schedule(self.work)
        self.assertEqual(waves, [["a"], ["b"]])
        self.assertEqual(waiting, ["c", "d", "decision", "ship"])
        report, _ = render(self.work, self.report)
        self.assertIn("Need observation", report.split("## Proposed")[0])

    def test_quiescent_queue_can_still_have_open_work(self):
        self.work["items"] = [self.work["items"][0], task("other", wait="External result")]
        report, active = render(self.work, self.report)
        self.assertFalse(active)
        self.assertIn("External result", report)
        self.assertIn("No further wave", report)
        self.work["items"].pop()
        self.assertFalse(render(self.work, self.report)[1])

    def test_information_does_not_request_approval_or_reorder_work(self):
        before = schedule(self.work)[1:]
        row = self.work["items"][1]
        row["brief"] = dict(kind="info", summary="Scores are provisional.",
                            context="Pilot", judgment="Challenge a false premise.",
                            revisit="Before adopting a rule")
        report, _ = render(self.work, self.report)
        self.assertIn("For information", report)
        self.assertNotIn("Decision needed", report)
        self.assertEqual(schedule(self.work)[1:], before)
        row["question"] = "Approve the scores?"
        with self.assertRaisesRegex(ValueError, "informational"):
            render(self.work, self.report)

    def test_a_later_choice_stays_blocked_and_must_explain_the_tradeoff(self):
        row = next(r for r in self.work["items"] if r["id"] == "decision")
        row["question"] = "Change the default?"
        schedule(self.work)  # Historical snapshots predate briefs.
        with self.assertRaisesRegex(ValueError, "brief"):
            render(self.work, self.report)
        row["brief"] = dict(kind="later", summary="Keep the existing default.",
                            context="Two edits share one check.", judgment="Weigh review cost.",
                            recommendation="Split checks.")
        with self.assertRaisesRegex(ValueError, "alternative"):
            render(self.work, self.report)
        row["brief"]["alternative"] = "Keep one check."
        self.assertIn("Can wait", render(self.work, self.report)[0])
        row["brief"]["kind"] = "now"
        self.assertIn("Decision needed", render(self.work, self.report)[0])
        self.assertIn("decision", schedule(self.work)[2])
        row.pop("wait")
        with self.assertRaisesRegex(ValueError, "waits"):
            schedule(self.work)

    def test_halt_on_invalid_or_unaccounted_scope(self):
        for changes in [dict(limit=0), dict(next_limit=True), dict(scope=[]),
                        dict(scope=["a"]), dict(scope=["unknown"]), dict(scope=["initial"] * 2),
                        dict(scope=["initial", "a"]), dict(limit=2, scope=["initial", "a"])]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                schedule(dict(self.work, **changes))

    def test_halt_on_broken_graph_or_ambiguous_status(self):
        for row in [task("a"), task("bad", after=["unknown"]), task("bad", after=["a"], evidence="x"),
                    task("bad", wait="pause", evidence="x"), task("bad", waits="Ask Rob"),
                    task("bad", evidence=" "), task("bad", after=["bad"], wait="Ask Rob")]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                schedule(dict(self.work, items=self.work["items"] + [row]))

    def test_only_a_successful_explicit_refresh_updates_the_pause(self):
        with tempfile.TemporaryDirectory() as tmp, patch("loop.ROOT", Path(tmp)), \
                patch("loop.checkpoint", return_value=self.report), \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            work = Path(tmp) / "work.json"
            saved = Path(tmp) / "NEXT.md"
            (Path(tmp) / "result.md").write_bytes(b"outcome")
            work.write_text(json.dumps(self.work), encoding="utf-8")
            saved.write_bytes(b"previous")
            with patch("sys.argv", ["loop.py"]):
                self.assertEqual(main(), 1)
                self.assertEqual(saved.read_bytes(), b"previous")
            with patch("sys.argv", ["loop.py", "--refresh"]):
                self.assertEqual(main(), 0)
            expected = saved.read_bytes()
            self.assertEqual(expected, render(self.work, self.report)[0].encode())
            self.report["untriaged"].append("new")
            with patch("sys.argv", ["loop.py", "--notes", "example"]):
                self.assertEqual(main(), 0)
            work.write_text("{}", encoding="utf-8")
            with patch("sys.argv", ["loop.py", "--refresh"]):
                self.assertEqual(main(), 1)
            self.assertEqual(saved.read_bytes(), expected)

    def test_missing_evidence_file_halts_refresh(self):
        with tempfile.TemporaryDirectory() as tmp, patch("loop.ROOT", Path(tmp)), \
                patch("loop.checkpoint", return_value=self.report), \
                patch("sys.argv", ["loop.py", "--refresh"]), redirect_stderr(StringIO()) as err:
            (Path(tmp) / "work.json").write_text(json.dumps(self.work), encoding="utf-8")
            self.assertEqual(main(), 1)
            self.assertIn("Missing evidence file for initial", err.getvalue())
            self.assertFalse((Path(tmp) / "NEXT.md").exists())
