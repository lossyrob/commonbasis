"""Exercise a different project and its checkpoints without touching the working tree."""
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import loop
import project
from experiments.git_fixture import isolate_git


class ProjectTests(unittest.TestCase):
    def setUp(self):
        isolate_git(self)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.file = self.root / "service.md"
        self.file.write_bytes(b"# Service\n## Limits\nSix slots\n## Other\nX\n")
        (self.root / "intent.md").write_text("Allow rollback", encoding="utf8")
        self.state = {
            "milestone": "Reliable recovery", "record": "limits", "update": "Reviewed yesterday",
            "facts": {}, "commitments": {}
        }
        for key, ref in [("limits", "service.md#limits"), ("intent", "intent.md"), ("other", "service.md#other")]:
            self.state["facts"][key] = dict(source=ref, observed="Account of " + key,
                                            sha256=project.fingerprint(self.root, ref))
        self.rows = self.state["commitments"]
        for key, evidence in [("deploy", "limits"), ("rollback", "limits"), ("logging", "other")]:
            self.rows[key] = dict(goal=key, intent="intent", basis=[evidence],
                                  assessment="Previous conclusion", reopen="capacity changes.")
        self.rows["deploy"].update(gap="Unknown overlap", step="Try a rollback", work=["approval"])
        self.work = dict(project="project.json", items=[
            dict(id="approval", title="Go live?", source="intent.md", finish="Authorized", wait="Ask owner")])
        self.save()

    def save(self):
        for name, data in [("project", self.state), ("work", self.work)]:
            (self.root / (name + ".json")).write_text(json.dumps(data), encoding="utf8")

    def plan(self):
        return loop.current_plan(self.root, loop.schedule(self.work)[0], dict(passages=[], untriaged=[]))

    def run_cli(self, *args):
        out, err = StringIO(), StringIO()
        with patch("loop.ROOT", self.root), patch("sys.argv", ["loop.py", *args]), \
                patch("loop.checkpoint", return_value=dict(passages=[], untriaged=[])), \
                redirect_stdout(out), redirect_stderr(err):
            status = loop.main()
        return status, out.getvalue(), err.getvalue()

    def add_probe(self):
        probe = dict(question="Can overlap exhaust capacity?", check="Check both versions together.",
                     basis=["limits"])
        self.rows["deploy"].update(condition="Both versions fit.", probes={"overlap": probe})
        self.save()
        return probe

    def review(self, probe, outcome="Answered"):
        probe["finding"] = dict(outcome=outcome, evidence="limits")
        self.save()
        reading = self.plan()["rows"][0]["probes"]["overlap"]
        self.assertEqual(reading["status"], "Recheck")
        self.assertEqual(reading["proposed"], probe["finding"])
        probe["finding"]["reviewed"] = reading["review_key"]
        self.save()
        return reading["review_key"]

    def test_question_displaces_advice_until_its_own_evidence_answers_it(self):
        probe = self.add_probe()
        plan = self.plan()
        row = plan["rows"][0]
        self.assertEqual((row["kind"], row["action"]), ("Check condition", probe["check"]))
        self.assertEqual(plan["recheck_options"], ["approval"])
        self.assertEqual(plan["decisions"], [])
        self.assertEqual(row["probes"]["overlap"]["status"], "Open")
        self.assertNotIn("Try a rollback", project.render(plan, {"approval": self.work["items"][0]}))
        self.assertIsNone(row["probes"]["overlap"]["review_key"])
        self.review(probe, "Gap")
        self.assertEqual(self.plan()["rows"][0]["probes"]["overlap"]["status"], "Gap")
        self.work["items"][0].update(evidence="intent.md")
        self.work["items"][0].pop("wait")
        self.save()
        self.assertEqual(self.plan()["rows"][0]["action"], probe["check"])
        probe["finding"]["outcome"] = "Answered"
        self.save()
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        self.assertEqual(self.plan()["rows"][0]["probes"]["overlap"]["status"], "Recheck")
        self.assertIn(probe["check"], (self.root / "NEXT.md").read_text(encoding="utf8"))
        self.review(probe)
        plan = self.plan()
        self.assertEqual(plan["rows"][0]["action"], "Try a rollback")
        self.assertEqual(plan["rows"][1]["kind"], "Monitor")
        self.assertIn("Answered", project.render(plan, {}, brief=True))
        self.assertNotIn(probe["check"], project.render(plan, {}))

    def test_review_distinguishes_intent_from_observations_but_ignores_their_order(self):
        probe = self.add_probe()
        entry = self.rows["deploy"]
        entry["basis"].append("other")
        probe["basis"].append("other")
        self.save()
        self.review(probe)
        probe["basis"].reverse()
        self.save()
        self.assertEqual(self.plan()["rows"][0]["probes"]["overlap"]["status"], "Answered")
        probe["finding"]["evidence"] = "other"
        self.save()
        self.assertEqual(self.plan()["rows"][0]["probes"]["overlap"]["status"], "Recheck")
        probe["finding"]["evidence"] = "limits"
        entry["intent"] = "other"
        entry["basis"] = ["limits", "intent"]
        probe["basis"] = ["limits", "intent"]
        self.save()
        self.assertEqual(self.plan()["rows"][0]["probes"]["overlap"]["status"], "Recheck")

    def test_validate_task_before_resolving_its_evidence(self):
        self.work["items"][0]["evidence"] = 3
        self.save()
        status, _, err = self.run_cli("--refresh")
        self.assertEqual(status, 1)
        self.assertIn("approval needs a nonempty evidence", err)

    def test_review_belongs_to_one_question_and_version(self):
        probe = self.add_probe()
        def reading():
            return self.plan()["rows"][0]["probes"]["overlap"]
        self.review(probe)
        self.assertEqual(reading()["status"], "Answered")
        self.rows["deploy"]["condition"] += " Even at peak."
        self.save()
        self.assertEqual(reading()["status"], "Recheck")
        self.rows["deploy"]["condition"] = "Both versions fit."
        self.file.write_text("## Limits\nNew limit\n## Other\nX\n", encoding="utf8")
        self.save()
        self.assertIsNone(reading()["review_key"])
        self.assertNotIn("evidence", reading())
        self.state["facts"]["limits"]["sha256"] = project.fingerprint(self.root, "service.md#limits")
        self.save()
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        self.assertEqual(reading()["status"], "Recheck")
        self.assertIn("Check both versions together.", (self.root / "NEXT.md").read_text(encoding="utf8"))
        self.assertEqual(self.plan()["rows"][1]["kind"], "Monitor")
        with patch("loop.capture", return_value='{"passages":[],"untriaged":[]}'):
            self.assertEqual(json.loads(self.run_cli("--probes")[1])["deploy"]["probes"]["overlap"], reading())

    def test_probe_links_and_companion_questions(self):
        original = deepcopy(self.state)
        probe = self.add_probe()
        key = self.review(probe)
        self.rows["deploy"]["probes"]["other"] = dict(probe, question="Will both fit tomorrow?",
            check="Inspect tomorrow.", finding=dict(outcome="Answered", evidence="limits", reviewed=key))
        self.save()
        self.assertEqual(self.plan()["rows"][0]["probes"]["other"]["status"], "Recheck")
        items = loop.schedule(self.work)[0]
        changes = project.compare(self.root, original, self.state, items, items)
        self.assertIn("Probe deploy/other", "\n".join(changes))
        for bad in ([], ["other"], ["limits", "limits"]):
            probe["basis"] = bad
            self.save()
            with self.assertRaises(ValueError):
                self.plan()
        probe.update(basis=["limits"], finding=dict(outcome="Answered", evidence="other", reviewed=key))
        self.save()
        with self.assertRaises(ValueError):
            self.plan()

    def test_change_reaches_both_consumers_and_replaces_old_advice(self):
        self.file.write_text("# Service\n## Limits\nTen slots\n## Other\nX\n", encoding="utf8")
        plan = self.plan()
        self.assertEqual(plan["order"], ["deploy", "rollback"])
        self.assertEqual([r["stale"] for r in plan["rows"]], [["limits"], ["limits"], []])
        self.assertNotIn("Try a rollback", project.render(plan, {"approval": self.work["items"][0]}))
        self.assertEqual(self.plan(), plan)
        self.assertEqual(plan["outstanding"], ["approval"])
        self.assertEqual(self.work["items"][0]["wait"], "Ask owner")

    def test_scope_and_line_endings(self):
        original = self.file.read_bytes()
        self.assertNotIn(b"\r", original)
        self.file.write_bytes(original.replace(b"\n", b"\r\n"))
        self.assertEqual(self.plan()["order"], ["deploy"])
        self.file.write_bytes(self.file.read_bytes().replace(b"X", b"Y"))
        self.assertEqual(self.plan()["order"], ["logging", "deploy"])

    def test_refresh_never_accepts_changed_source_or_proves_completeness(self):
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        before = (self.root / "project.json").read_bytes()
        self.file.unlink()
        self.assertIn("stale", self.run_cli()[2])
        preview = self.run_cli("--plan")[1]
        self.assertIn("missing or ambiguous", preview)
        self.assertNotIn("Previous conclusion", preview)
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        self.assertEqual((self.root / "project.json").read_bytes(), before)
        self.assertEqual(self.run_cli()[1], preview)
        page = (self.root / "simplex.html").read_text(encoding="utf8")
        embedded = json.loads(page.split('id="data">')[1].split("</script>")[0])
        self.assertEqual(embedded["plan"], self.plan())
        self.assertIn("Ask owner", embedded["now"]["text"])

    def test_facts_exclude_assessment_and_advice(self):
        status, output, _ = self.run_cli("--facts")
        self.assertEqual(status, 0)
        self.assertEqual(set(json.loads(output)), set(self.state["facts"]))
        self.assertNotIn("Previous conclusion", output)
        self.assertNotIn("Try a rollback", output)

    def test_handoff_omits_repeated_evidence_but_keeps_decisions_and_warnings(self):
        saved = self.root / "NEXT.md"
        status, full, _ = self.run_cli("--refresh")
        self.assertEqual(status, 0)
        initial = saved.read_text(encoding="utf8")
        for text in ("Try a rollback", "Unknown overlap", "Ask owner", "Revisit when capacity changes."):
            self.assertIn(text, initial)
        self.assertIn("Account of limits", full)
        self.assertNotIn("Account of limits", initial)
        self.state["facts"]["limits"]["observed"] = "Same capacity, clarified scope"
        self.save()
        self.assertEqual(self.run_cli()[0], 0)
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        self.assertEqual(saved.read_text(encoding="utf8"), initial)
        page = (self.root / "simplex.html").read_text(encoding="utf8")
        data = json.loads(page.split('id="data">')[1].split("</script>")[0])
        self.assertIn("clarified scope", data["docs"]["NEXT.md"])
        self.assertEqual(data["now"]["text"], initial)
        self.file.write_text("## Limits\nNew limit\n## Other\nX\n", encoding="utf8")
        self.assertIn("stale", self.run_cli()[2])
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        changed = saved.read_text(encoding="utf8")
        self.assertIn("service.md#limits (changed)", changed)
        self.assertIn("clarified scope", changed)
        self.assertNotIn("Try a rollback", changed)
        self.assertIn("Ask owner", changed)

    def test_operator_request_changes_the_handoff_without_unblocking_work(self):
        task = self.work["items"][0]
        task.update(question="Allow overlap?", brief=dict(
            kind="later", summary="We need six more slots.", context="The two releases overlap.",
            judgment="Weigh delay against cost.", recommendation="Add capacity.", alternative="Delay release."))
        self.save()
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        later = (self.root / "NEXT.md").read_text(encoding="utf8")
        self.assertIn("Can wait", later)
        self.assertIn("No recorded decision is due", later)
        self.assertNotIn(task["question"], later)
        task["brief"]["kind"] = "now"
        self.save()
        self.assertIn("stale", self.run_cli()[2])
        status, expanded, _ = self.run_cli("--refresh")
        self.assertEqual(status, 0)
        for text in (expanded, (self.root / "NEXT.md").read_text(encoding="utf8")):
            for term in (task["question"], "Ask owner", "Add capacity.", "Delay release.", "Try a rollback"):
                self.assertEqual(text.count(term), 1)
            self.assertLess(text.index(task["question"]), text.index("Try a rollback"))
        self.assertEqual(self.plan()["decisions"], ["approval"])
        self.assertEqual(loop.schedule(self.work)[2], ["approval"])
        self.file.write_text("## Limits\nUnknown\n## Other\nX\n", encoding="utf8")
        check = self.run_cli("--plan")[1]
        self.assertIn(task["question"], check)
        self.assertIn("Ask owner", check)
        self.assertIn("Recheck the evidence", check)
        self.assertNotIn("Add capacity.", check)
        task.pop("wait")
        task["evidence"] = "intent.md"
        self.save()
        self.assertEqual(self.plan()["decisions"], [])
        self.assertNotIn(task["question"], self.run_cli("--plan")[1])

    def test_references_show_only_source_locations(self):
        status, output, _ = self.run_cli("--references")
        self.assertEqual(status, 0)
        self.assertEqual(output.splitlines(), ["intent.md", "service.md#limits", "service.md#other"])

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Example", "-c", "user.email=a@example.org",
                                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=disabled",
                                        *args], cwd=self.root, stderr=subprocess.PIPE).decode().strip()

    def commit(self, label):
        self.git("add", ".")
        self.git("commit", "-m", label)
        return self.git("rev-parse", "HEAD")

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_against_keeps_old_dependencies_visible_after_local_review(self):
        git = self.git
        git("init")
        git("add", ".")
        git("commit", "-m", "Initial review")
        (self.root / "intent.md").write_bytes(b"Allow rollback\r\n")
        status, changed, _ = self.run_cli("--against", "HEAD")
        self.assertEqual(status, 0)
        self.assertIn('intent.md (changed) — approval source · open work ["approval"]', changed)
        (self.root / "intent.md").write_text("Allow rollback", encoding="utf8")
        self.file.write_text("## Limits\nTwelve slots\n## Other\nX\n", encoding="utf8")
        self.state["facts"]["limits"]["sha256"] = project.fingerprint(self.root, "service.md#limits")
        self.rows["rollback"]["basis"] = ["other"]
        self.work["items"][0]["wait"] = "Ask a different owner"
        self.save()
        self.assertFalse(any(row["stale"] for row in self.plan()["rows"]))
        before = git("diff")
        status, output, _ = self.run_cli("--against", "HEAD")
        self.assertEqual(status, 0)
        self.assertIn(git("rev-parse", "HEAD"), output)
        self.assertEqual(output.count("service.md#limits (changed since reviewed, record edited)"), 2)
        self.assertIn("task approval changed", output)
        self.assertIn("rollback — commitment edited", output)
        self.assertIn('Evidence limits (service.md#limits) — goals ["deploy", "rollback"] → ["deploy"]', output)
        self.assertIn('Task approval wait — "Ask owner" → "Ask a different owner"', output)
        self.assertIn("logging — no direct change found", output)
        self.assertNotIn("Task inputs to inspect", output)
        self.assertEqual(git("diff"), before)
        self.assertFalse((self.root / "NEXT.md").exists())

    def test_against_reports_removed_sources_and_commitments_and_new_gaps(self):
        prior = deepcopy(self.state)
        self.file.unlink()
        del self.rows["rollback"], self.state["facts"]["limits"]
        self.rows["deploy"]["basis"] = []
        self.rows["new"] = dict(self.rows["logging"], goal="new goal")
        self.state["record"] = "other"
        items = loop.schedule(self.work)[0]
        result = "\n".join(project.compare(self.root, prior, self.state, items, items))
        self.assertIn("rollback — commitment removed", result)
        self.assertIn("service.md#limits (missing or ambiguous since reviewed, record removed)", result)
        self.assertIn("new goal — new commitment", result)
        self.assertIn("Current check for deploy — Find evidence", result)
        self.assertIn("Current check for new goal — Recheck", result)
        self.assertNotIn("Try a rollback", result)

    def comparison(self, change):
        """Keep the prior records and all source files fixed."""
        state, work = deepcopy(self.state), deepcopy(self.work)
        change(state["commitments"], work["items"])
        return "\n".join(project.compare(self.root, self.state, state,
                                         loop.schedule(self.work)[0], loop.schedule(work)[0]))

    def test_shared_evidence_can_be_unlinked_while_the_source_still_matches(self):
        self.rows["rollback"]["basis"].append("other")
        before = self.comparison(lambda rows, tasks: None)
        reordered = self.comparison(lambda rows, tasks: rows["rollback"]["basis"].reverse())
        self.assertEqual(before, reordered)
        removed = self.comparison(lambda rows, tasks: rows["rollback"]["basis"].remove("limits"))
        self.assertIn('Evidence limits (service.md#limits) — goals ["deploy", "rollback"] → ["deploy"]', removed)
        self.assertNotIn("changed since reviewed", removed)

    def test_show_the_difference_between_copying_and_moving_a_task(self):
        def copy_link(rows, tasks):
            rows["rollback"]["work"] = ["approval"]

        def move_link(rows, tasks):
            copy_link(rows, tasks)
            del rows["deploy"]["work"]

        self.assertIn('Task approval — goals ["deploy"] → ["deploy", "rollback"]', self.comparison(copy_link))
        self.assertIn('Task approval — goals ["deploy"] → ["rollback"]', self.comparison(move_link))

    def test_a_new_goal_can_use_a_former_evidence_link_as_intent(self):
        def replace(rows, tasks):
            rows["audit"] = dict(rows.pop("rollback"), intent="limits", basis=["intent"])

        result = self.comparison(replace)
        self.assertIn('Evidence limits (service.md#limits) — goals ["deploy", "rollback"] → ["deploy"]', result)
        self.assertIn('Intent limits (service.md#limits) — goals [] → ["audit"]', result)
        self.assertIn('Evidence intent (intent.md) — goals [] → ["audit"]', result)

    def test_same_fact_id_can_point_to_a_different_source(self):
        current = deepcopy(self.state)
        current["facts"]["limits"] = dict(self.state["facts"]["other"])
        items = loop.schedule(self.work)[0]
        result = "\n".join(project.compare(self.root, self.state, current, items, items))
        self.assertEqual(result.count('Observation limits source — "service.md#limits" → "service.md#other"'), 1)
        self.assertNotIn("— goals", result)

    def test_same_recommendation_can_hide_a_different_choice(self):
        task = self.work["items"][0]
        task.update(question="Apply the exception?", brief=dict(
            kind="later", summary="Check scope", context="Red only", example="One address",
            judgment="Editor decides", recommendation="Check the rule", alternative="Hold both"))
        for key in task["brief"]:
            value = "now" if key == "kind" else 'Only "Blue"\nnew list'
            changed = self.comparison(lambda rows, tasks: tasks[0]["brief"].update({key: value}))
            self.assertIn(f'Task approval {key} — "{task["brief"][key]}" → {json.dumps(value)}', changed)
            if key != "recommendation":
                self.assertNotIn("Check the rule", changed)
        removed = self.comparison(lambda rows, tasks: tasks[0]["brief"].pop("example"))
        self.assertIn('Task approval example — "One address" → (absent)', removed)
        task.pop("question")
        task["brief"] = dict(kind="info", summary="Check", context="Route", judgment="Desk", revisit="Order")
        changed = self.comparison(lambda rows, tasks: tasks[0]["brief"].update(revisit="Inquiry"))
        self.assertIn('Task approval revisit — "Order" → "Inquiry"', changed)

    def test_order_prerequisite_and_recommendation_are_different_changes(self):
        self.work["items"].extend(dict(id=k, title=k, source="intent.md", finish=k, evidence="intent.md")
                                  for k in ("merge", "verify"))
        task = self.work["items"][0]
        task.update(after=["merge", "verify"], question="Proceed?",
                    brief=dict(kind="later", summary="Review", context="Scope", judgment="Risk",
                               recommendation="Recommended after both steps.", alternative="Wait"))
        self.rows["deploy"]["work"].append("merge")
        self.rows["logging"]["work"] = ["approval"]

        def reorder(rows, tasks):
            rows["deploy"]["work"].reverse()
            tasks[0]["after"].reverse()

        before = self.comparison(lambda rows, tasks: None)
        self.assertEqual(before, self.comparison(reorder))
        dropped = self.comparison(lambda rows, tasks: tasks[0]["after"].pop())
        self.assertEqual(dropped.count('Task approval prerequisites — ["merge", "verify"] → ["merge"]'), 1)
        for text in ("Recommended.", "Approved after both steps."):
            changed = self.comparison(lambda rows, tasks: tasks[0]["brief"].update(recommendation=text))
            self.assertIn(f'Task approval recommendation — "Recommended after both steps." → "{text}"', changed)
            self.assertIn("no authority", changed)
            self.assertNotIn("prerequisites —", changed)

        def combined(rows, tasks):
            tasks[0]["after"].pop()
            tasks[0]["brief"]["recommendation"] = "Approved after both steps."

        both = self.comparison(combined)
        self.assertIn('Task approval prerequisites — ["merge", "verify"] → ["merge"]', both)
        self.assertIn('Task approval recommendation — "Recommended after both steps." → "Approved after both steps."', both)
        self.assertEqual(task["wait"], "Ask owner")

    def test_review_a_changed_proposal_and_removed_wait_without_clearing_anything(self):
        def revise(rows, tasks):
            rows["deploy"]["step"] = "Approved"
            del tasks[0]["wait"]

        result = self.comparison(revise)
        self.assertIn('Goal deploy step — "Try a rollback" → "Approved"', result)
        self.assertIn('Task approval wait — "Ask owner" → (absent)', result)
        self.assertEqual(self.work["items"][0]["wait"], "Ask owner")
        self.assertEqual(self.plan()["outstanding"], ["approval"])
        self.assertEqual(self.plan()["decisions"], [])

    def test_prerequisite_evidence_can_change_without_editing_a_directly_linked_task(self):
        self.work["items"].append(dict(id="verify", title="Check capacity", source="intent.md",
                                       finish="Checked", evidence="service.md#limits"))
        self.work["items"][0]["after"] = ["verify"]
        for field, original in (("source", "intent.md"), ("evidence", "service.md#limits")):
            with self.subTest(field=field):
                changed = self.comparison(lambda rows, tasks: tasks[1].update({field: "service.md#other"}))
                self.assertIn(f'Task verify {field} — "{original}" → "service.md#other"', changed)
                self.assertIn('Downstream of verify · open work ["approval"]', changed)
                self.assertNotIn("task approval changed", changed)
                self.assertNotIn("prerequisites —", changed)

    def test_prerequisite_only_edit_reaches_open_work_and_ignores_reordering(self):
        self.work["items"][0]["after"] = ["prepare"]
        for key in ("first", "second", "prepare"):
            self.work["items"].append(dict(id=key, title=key, source="intent.md", finish="Run",
                evidence="intent.md", after=["first", "second"] if key == "prepare" else []))
        reorder = self.comparison(lambda rows, tasks: tasks[-1]["after"].reverse())
        self.assertNotIn("Downstream", reorder)
        drop = self.comparison(lambda rows, tasks: tasks[-1]["after"].pop())
        self.assertIn('Downstream of prepare · open work ["approval"]', drop)

    def test_changed_input_and_removed_route_retain_only_real_paths(self):
        old = self.file.read_text()
        self.file.write_text(old.replace("Six", "Seven"))
        before = {
            "test": dict(source="service.md#limits", evidence="intent.md"),
            "check": dict(source="intent.md", evidence="intent.md", after=["test"]),
            "prior": dict(source="intent.md", after=["check"]),
            "current": dict(source="intent.md"),
            "both": dict(source="intent.md", after=["test"]),
            "finished": dict(source="intent.md", after=["test"]),
            "unrelated": dict(source="intent.md")}
        after = deepcopy(before)
        after["check"].pop("after")
        after["current"]["after"] = ["test"]
        after["finished"]["evidence"] = "intent.md"
        # Joining edges from the two revisions would invent a path through check.
        after["unrelated"]["after"] = ["check"]
        line, = project.task_inputs(self.root, before, after, lambda name: old if name == "service.md" else "Allow rollback")
        self.assertIn('open work via current links ["both", "current"] · via base only ["prior"]', line)
        self.assertNotIn("finished", line)
        self.assertNotIn("unrelated", line)

    def test_removed_task_still_points_to_outstanding_consumers(self):
        self.work["items"][0]["after"] = ["check"]
        self.work["items"].append(dict(id="check", title="Check", source="intent.md",
                                       finish="Run", evidence="intent.md"))
        def remove(rows, tasks):
            tasks.pop()
            tasks[0].pop("after")

        text = self.comparison(remove)
        self.assertIn('Downstream of check · open work via current links [] · via base only ["approval"]', text)

    def test_task_references_compare_only_the_cited_section_and_name_open_consumers(self):
        rows = {
            "run": dict(source="https://example.org/run", evidence="service.md#limits"),
            "index": dict(source="intent.md", evidence="intent.md", after=["run"]),
            "publish": dict(source="intent.md", after=["index"], wait="Ask first"),
            "repeat": dict(source="service.md#limits", after=["run", "index"]),
            "other": dict(source="service.md#other"),
        }
        files = {"service.md": self.file.read_text(), "intent.md": "Allow rollback"}

        def check():
            return project.task_inputs(self.root, rows, rows, files.__getitem__)

        self.assertEqual(check(), [])
        self.file.write_bytes(b"# Service\r\n## Limits\r\nSix slots\r\n## Other\r\nX\r\n")
        self.assertEqual(check(), [])
        self.file.write_text(files["service.md"].replace("Six", "Five"))
        line, = check()
        for part in ["service.md#limits", "run evidence", "repeat source", "publish", "changed"]:
            self.assertIn(part, line)
        self.assertNotIn("other", line)
        self.assertIn("open work [\"publish\", \"repeat\"]", line)
        self.assertEqual(rows["publish"]["wait"], "Ask first")
        self.file.write_text(files["service.md"] + "\n## Limits\nAnother\n")
        self.assertIn("unavailable", check()[0])

    def test_task_comparison_distinguishes_missing_inputs_and_retargeting(self):
        rows = {"one": dict(source="service.md#limits")}
        def compare(previous, current=rows):
            return project.task_inputs(self.root, rows, current, lambda name: previous)
        self.assertIn("unavailable at base", compare(None)[0])
        self.assertEqual(compare(None, {"one": dict(source="intent.md")}), [])
        old = self.file.read_text()
        self.file.unlink()
        self.assertIn("unavailable in checkout", compare(old)[0])
        self.assertIn("unavailable in both", compare(None)[0])

    def test_task_comparison_rejects_a_reference_outside_the_checkout(self):
        items = {"bad": dict(source="../private.md")}
        with self.assertRaisesRegex(ValueError, "Invalid project source"):
            project.task_inputs(self.root, items, items, lambda name: self.fail("read outside root"))

    def decision_source(self):
        task = self.work["items"][0]
        task.update(source="cost.md#plan", question="Run study?", brief=dict(
            kind="later", summary="At most 120 minutes", context="Testing", judgment="Check budget",
            recommendation="Start small", alternative="Wait"))
        source = self.root / "cost.md"
        source.write_text("## Plan\n120 minutes\n## Notes\nLater\n", encoding="utf8")
        self.state["facts"]["budget"] = dict(source=task["source"], observed="Review budget",
            sha256=project.fingerprint(self.root, task["source"]))
        self.state["briefs"] = {"approval": ["budget"]}
        self.save()
        return task, source

    def test_deferred_brief_survives_refresh_but_stale_options_stay_withheld(self):
        task, path = self.decision_source()
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        path.write_text("## Plan\n120 minutes\n## Notes\nChanged\n", encoding="utf8")
        self.assertEqual(self.plan()["brief_reviews"], {})
        path.write_text("## Plan\n240 minutes\n", encoding="utf8")
        self.assertIn("stale", self.run_cli()[2])
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        self.assertIn("cost.md#plan (changed)", (self.root / "NEXT.md").read_text(encoding="utf8"))
        self.assertEqual(self.plan()["decisions"], [])
        self.assertEqual(self.plan()["recheck_options"], ["approval"])
        self.assertFalse(any(r["stale"] for r in self.plan()["rows"]))
        task["brief"]["kind"] = "now"
        self.save()
        report = self.run_cli("--plan")[1]
        for detail in ("Run study?", "Ask owner", "cost.md#plan (changed)"):
            self.assertIn(detail, report)
        for detail in ("120 minutes", "Start small"):
            self.assertNotIn(detail, report)
        self.assertEqual(self.plan()["decisions"], ["approval"])
        path.unlink()
        self.assertIn("missing or ambiguous", self.plan()["brief_reviews"]["approval"])

    def test_compare_brief_coverage_and_reviewed_version(self):
        task, path = self.decision_source()
        prior = deepcopy(self.state)
        path.write_text("## Plan\nNew terms\n", encoding="utf8")
        self.state["facts"]["budget"]["sha256"] = project.fingerprint(self.root, task["source"])
        self.save()
        self.assertEqual(self.plan()["brief_reviews"], {})
        items = loop.schedule(self.work)[0]
        lines = project.compare(self.root, prior, self.state, items, items)
        self.assertIn("- Brief approval observation budget edited", lines)
        task["source"] = "other.md"
        self.save()
        self.assertIn("outside", self.plan()["brief_reviews"]["approval"])
        for refs in [[], ["unknown"], ["budget", "budget"]]:
            self.state["briefs"]["approval"] = refs
            self.save()
            with self.assertRaisesRegex(ValueError, "Invalid observation list"):
                self.plan()

    def lookup(self, key="approval", **extra):
        report = dict(passages=[], untriaged=[], **extra)
        with patch("loop.capture", return_value=json.dumps(report).encode()) as read:
            status, out, err = self.run_cli("--task", key)
        self.assertEqual(status, 0, err)
        read.assert_called_once_with(loop.REPLAY)
        return json.loads(out)

    def by_source(self, source, **extra):
        report = dict(passages=[], untriaged=[], **extra)
        with patch("loop.capture", return_value=json.dumps(report).encode()) as read:
            status, out, err = self.run_cli("--source", source)
        self.assertEqual(status, 0, err)
        read.assert_called_once_with(loop.REPLAY)
        return json.loads(out)

    def source_reading(self, ref):
        with patch("loop.capture", return_value=b'{"passages":[],"untriaged":[]}'):
            status, out, err = self.run_cli("--source", ref, "--with-observations")
        self.assertEqual(status, 0, err)
        return json.loads(out)

    def test_source_reading_scopes_probes_and_keeps_the_original_route(self):
        probe = self.add_probe()
        self.rows["deploy"]["basis"].append("other")
        self.rows["deploy"]["probes"]["quiet"] = dict(
            question="Unrelated question", check="Other check", basis=["other"])
        self.review(probe, "Gap")
        ref = "service.md#limits"
        original = self.by_source(ref)
        link = dict(role="basis", source=ref, match="exact", status="unchanged")
        self.assertEqual(original, dict(
            source=ref, recorded=[], mentions=[], unread_passages=[], scope=project.SOURCE_SCOPE,
            goals=[dict(id=name, goal=name, via=[link]) for name in ("deploy", "rollback")],
            outstanding=[dict(id="approval", title="Go live?", source="intent.md", wait="Ask owner",
                              recheck=["Check both versions together. Other check"],
                              via=[dict(role="goal", id="deploy")], decision_due=False)]))
        before = {f: f.read_bytes() for f in self.root.iterdir()}
        view = self.source_reading(ref)
        self.assertEqual(original["outstanding"], view["outstanding"])
        first, second = view["goals"]
        self.assertEqual(first["via"][0]["observation"], "limits")
        self.assertEqual(first["intent"], "intent")
        self.assertEqual(first["condition"], "Both versions fit.")
        self.assertEqual(list(first["probes"]), ["overlap"])
        self.assertEqual(first["probes"]["overlap"]["status"], "Gap")
        self.assertEqual(first["probes"]["overlap"]["evidence"], "limits")
        self.assertEqual(second["probes"], {})
        self.assertEqual(set(view["observations"]), {"limits", "intent"})
        self.assertEqual(view["observations"]["limits"]["observed"], "Account of limits")
        self.assertEqual(self.source_reading("untracked")["observations"], {})
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.iterdir()})

    def test_source_reading_rechecks_other_inputs_and_unreviewed_changes(self):
        probe = self.add_probe()
        self.rows["deploy"]["basis"].append("other")
        probe["basis"].append("other")
        self.review(probe)
        source = "service.md#other"
        view = self.source_reading(source)
        self.assertEqual(view["goals"][0]["probes"]["overlap"]["status"], "Answered")
        self.assertEqual(view["observations"]["limits"]["source"], "service.md#limits")
        self.file.write_text("## Other\nX\n", encoding="utf-8")
        stale = self.source_reading(source)
        check = stale["goals"][0]["probes"]["overlap"]
        self.assertEqual(check["status"], "Recheck")
        self.assertEqual(check["stale"], ["limits"])
        self.assertNotIn("evidence", check)
        self.assertNotIn("observed", stale["observations"]["limits"])
        self.file.write_text("# Service\n## Limits\nSix slots\n## Other\nX\n", encoding="utf-8")
        probe["check"] = "A different check"
        self.save()
        check = self.source_reading("intent.md")["goals"][0]["probes"]["overlap"]
        self.assertEqual(check["status"], "Recheck")
        self.assertNotIn("evidence", check)
        self.assertNotIn("proposed", check)
        self.assertNotIn("stale", check)

    def test_source_reading_keeps_mentions_separate(self):
        self.file.write_text("## Limits\n[lead](sample.py)\n## Other\nX\n", encoding="utf-8")
        view = self.source_reading("sample.py")
        self.assertEqual(view["mentions"][0]["status"], "changed")
        self.assertEqual(view["goals"], [])
        self.assertEqual(view["observations"], {})
        with self.assertRaises(SystemExit):
            self.run_cli("--incoming", "--with-observations")

    def incoming(self, post, success=True):
        with patch("loop.capture", return_value=b'{"passages":[],"untriaged":[]}'), \
                patch("sys.stdin", StringIO(json.dumps(post))):
            status, out, err = self.run_cli("--incoming")
        self.assertEqual(status, 0 if success else 1, err)
        if success:
            return json.loads(out)
        self.assertEqual(out, "")
        self.assertTrue(err)

    def test_incoming_separates_parent_link_and_thread_without_accepting_any(self):
        repo = "https://github.com/lossyrob/simplex/"
        thread = repo + "discussions/1"
        parent = thread + "#discussioncomment-31"
        linked = repo + "issues/6#issuecomment-82"
        url = thread + "#discussioncomment-39"
        self.file.write_text(f"## Limits\n[original]({parent}) [general]({thread})\n"
                             f"## Other\n[answer]({linked})", encoding="utf8")
        self.work["items"][0]["source"] = linked
        self.save()
        before = {f: f.read_bytes() for f in self.root.iterdir()}
        with patch("project.url_mentions", wraps=project.url_mentions) as scan:
            view = self.incoming(dict(url=url, replyTo=dict(url=parent),
                                      body=f"[answer]({linked}) {parent} {linked}."))
        scan.assert_called_once()
        self.assertTrue(view["parent_supplied"])
        first, second, third = view["leads"]
        self.assertEqual([x["roles"] for x in view["leads"]], [["post"], ["parent", "link"], ["link"]])
        self.assertEqual((first["exact_mentions"], first["other_mentions"]), ([], 1))
        self.assertEqual(second["exact_mentions"][0]["status"], "changed")
        self.assertEqual([x["outstanding"] for x in (first, second)], [[], []])
        self.assertEqual(third["outstanding"][0]["wait"], "Ask owner")
        self.assertEqual(third["exact_mentions"][0]["label"], "answer")
        for lead in view["leads"]:
            original = self.by_source(lead["url"])
            for key in ("outstanding", "recorded", "goals"):
                self.assertEqual(lead[key], original[key])
            self.assertEqual(lead["other_mentions"] + len(lead["exact_mentions"]), len(original["mentions"]))
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.iterdir()})

    def test_incoming_keeps_citations_across_the_repository_rename(self):
        old = "https://github.com/lossyrob/simplex/issues/6"
        new = old.replace("/simplex/", "/commonbasis/")
        self.file.write_text(f"## Limits\n[original]({old}) [later]({new})\n", encoding="utf8")
        self.work["items"][0]["source"] = old
        self.save()
        view = self.incoming(dict(url=new, body=f"{old} #6"))
        lead, = view["leads"]
        self.assertEqual((lead["url"], lead["roles"]), (new, ["post", "link"]))
        self.assertEqual([m["source"] for m in lead["exact_mentions"]], [old, new])
        self.assertEqual(view["unresolved_numbers"], {"#6": [old]})
        self.assertEqual(lead["outstanding"], self.by_source(old)["outstanding"])
        self.assertEqual(lead["outstanding"][0]["wait"], "Ask owner")
        self.incoming(dict(url=new.replace("commonbasis", "commonbasis2"), body=""), success=False)

    def test_incoming_does_not_guess_or_follow_non_tracker_links(self):
        repo = "https://github.com/lossyrob/simplex/"
        url = repo + "issues/2"
        self.file.unlink()
        body = (f"#2 {url}0 {url}/edit {url}?q=hi {url}#other {url}extra https://example.org/?x={url} "
                f"other-project https://github.com/elsewhere/simplex/issues/2 <{repo}pull/9> ../secret")
        view = self.incoming(dict(url=url, body=body))
        self.assertFalse(view["parent_supplied"])
        self.assertEqual([x["url"] for x in view["leads"]], [url, url + "0", repo + "pull/9"])
        self.assertEqual(view["leads"][0]["roles"], ["post"])
        self.assertNotIn("secret", json.dumps(view))
        self.assertIn("service.md#limits", view["unread_passages"])
        self.assertIn("no permission", view["scope"])

    def test_numbers_remain_unresolved_even_when_one_candidate_matches(self):
        repo = "https://github.com/lossyrob/simplex/"
        issue, thread = repo + "issues/2", repo + "discussions/2"
        self.file.write_text(f"## Limits\n[A]({issue}) [dup]({issue}) [B]({thread})\n"
                             f"## Other\n[C]({issue}0) [D]({issue}3#issuecomment-1)")
        self.work["items"][0]["source"] = issue
        self.save()
        body = "#2, #2 #20 #23 #24 issue#25 #26extra external/project#27 [url](https://example.org/#28)"
        result = self.incoming(dict(url=repo + "pull/4", body=body))
        self.assertEqual(result["unresolved_numbers"],
                         {"#2": [thread, issue], "#20": [issue + "0"], "#23": [], "#24": []})
        post, = result["leads"]
        self.assertFalse(post["outstanding"])

    def test_incoming_rejects_partial_or_unrecognized_posts(self):
        url = "https://github.com/lossyrob/simplex/issues/2"
        for post in [[], {}, dict(url=url), dict(url=url, body="", replyTo={}),
                     dict(url="intent.md", body=""), dict(url=url, body=None)]:
            self.incoming(post, success=False)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_incoming_between_reads_each_commit_without_using_the_checkout(self):
        git, commit = self.git, self.commit

        repo = "https://github.com/lossyrob/simplex/"
        issue, parent, post = repo + "issues/2", repo + "discussions/6#discussioncomment-8", repo + "pull/9"
        data = json.dumps(dict(url=post, body=f"#2 and [link]({parent})"))

        def compare(a, b, ok=True):
            with patch("loop.capture", side_effect=AssertionError("unexpected replay")), \
                    patch("sys.stdin", StringIO(data)):
                status, out, err = self.run_cli("--incoming-between", a, b)
            self.assertEqual(status, 0 if ok else 1, err)
            if ok:
                return json.loads(out)
            self.assertFalse(out)
            self.assertIn("project.json", err)

        git("init")
        (self.root / "project.json").unlink()
        legacy = commit("Before project records")
        self.save()
        first = f"## Limits\n[held]({parent})\n## Other\n[old]({post})"
        self.file.write_text(first)
        (self.root / "intent.md").write_text(f"[here]({parent})")
        old = commit("Original")
        self.state["facts"]["limits"]["observed"] = "A ruling was requested."
        self.save()
        self.file.write_text(f"## Limits\n[held]({parent})\n## Other\n[new]({issue})")
        (self.root / "intent.md").write_text(f"Different scope [here]({parent})")
        new = commit("Proposed")
        self.file.write_text(f"## Limits\n[held]({parent})\n## Other\n## Other\n")
        broken = commit("Ambiguous")
        self.file.write_text("Local edits must not leak")
        (self.root / "work.json").write_text("unparseable local draft")
        before = git("diff")
        result = compare(old, new)
        self.assertEqual(result["before"], dict(revision=old, unread_passages=[]))
        self.assertEqual(result["after"]["revision"], new)
        removed, linked, possible = result["leads"]
        self.assertEqual(removed["before_only"], ["service.md#other"])
        self.assertEqual(linked["same_text"], ["service.md#limits"])
        self.assertEqual(result["observation_edits"], [
            dict(passage="service.md#limits", id="limits", before="Account of limits",
                 after="A ruling was requested.")])
        self.assertEqual(linked["changed_text"], ["intent.md"])
        self.assertEqual((possible["roles"], possible["after_only"]), (["possible #2"], ["service.md#other"]))
        unknown = compare(new, broken)
        self.assertEqual(unknown["after"]["unread_passages"], ["service.md#other"])
        self.assertEqual(unknown["leads"][-1]["unread_counterpart"], ["service.md#other"])
        self.assertEqual(unknown["leads"][-1]["before_only"], [])
        reverse = compare(broken, new)["leads"][-1]
        self.assertEqual(reverse["after_only"], [])
        self.assertEqual(reverse["unread_counterpart"], ["service.md#other"])
        compare(legacy, new, False)
        data = data.replace("/simplex/", "/commonbasis/")
        renamed = compare(old, new)
        self.assertEqual(renamed["leads"][0]["before_only"], removed["before_only"])
        self.assertEqual(renamed["leads"][1]["same_text"], linked["same_text"])
        self.assertEqual(git("diff"), before)

    def test_invalid_reading_cannot_look_like_a_removed_observation(self):
        valid = self.state["facts"]
        for value in (None, "", "  ", False, []):
            broken = deepcopy(valid)
            broken["limits"]["observed"] = value
            for old, new in ((valid, broken), (broken, valid)):
                with self.assertRaisesRegex(ValueError, "observed"):
                    project.observation_edits(old, new, {"service.md#limits"})

    def test_reading_edits_keep_attribution_scoped_to_selected_passages(self):
        before = self.state["facts"]
        after = deepcopy(before)
        after["limits"]["source"] = "moved.md"
        after["review"] = dict(before["limits"], observed="A different reviewer")
        after["other"]["observed"] = "Unrelated"
        edits = project.observation_edits(before, after, {"service.md#limits"})
        self.assertEqual([(r["id"], r["before"], r["after"]) for r in edits],
                         [("limits", "Account of limits", None), ("review", None, "A different reviewer")])
        self.assertEqual(project.observation_edits(before, before, {"service.md#limits"}), [])
        revised = deepcopy(self.state)
        revised["facts"]["limits"]["observed"] = "Request pending"
        items = loop.schedule(self.work)[0]
        lines = project.compare(self.root, self.state, revised, items, items)
        self.assertIn('- Observation limits observed — "Account of limits" → "Request pending"', lines)

    def read_passage(self, at, ref="service.md#limits", *options):
        with patch("loop.capture", side_effect=AssertionError("unexpected replay")):
            status, out, err = self.run_cli("--at", at, "--passage", ref, *options)
        self.assertEqual(status, 0, err)
        return json.loads(out)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_reading_precedes_interpretation_at_the_same_commit(self):
        self.git("init")
        old = self.commit("Old reading")
        self.state["facts"]["limits"]["observed"] = "Corrected meaning"
        self.save()
        fixed = self.commit("Interpretation only")
        self.file.write_text("## Limits\nTen slots\n")
        changed = self.commit("Source only")
        self.file.write_text("## Limits\nLocal draft")
        for name in ("work.json", "project.json"):
            (self.root / name).write_text("unfinished")
        before = self.git("diff")
        ref = "service.md#limits"
        for rev, expected in [(old, "Account of limits"), (fixed, "Corrected meaning"), (changed, "Corrected meaning")]:
            direct = self.read_passage(rev)
            listing = json.loads(self.run_cli("--citations", ref, "--at", rev)[1])
            full = self.read_passage(rev, ref, "--with-observations")
            for result in (direct, listing, full):
                self.assertEqual(result["revision"], rev)
                self.assertEqual(result["file_sha256"], direct["file_sha256"])
                self.assertNotIn("Local draft", str(result))
            self.assertNotIn("observed", str(direct))
            self.assertNotIn("observed", str(listing))
            fact, = full["passages"][0]["citations"]
            self.assertEqual(fact.pop("observed"), expected)
            self.assertEqual(direct, full)
            self.assertEqual(fact["status"], "changed" if rev == changed else "unchanged")
        self.assertEqual(self.git("diff"), before)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_use_the_earlier_citation_set_even_when_sources_are_missing(self):
        self.git("init")
        original = self.commit("Original")
        self.file.write_text("## Limits\nOne\n## Limits\nTwo")
        duplicate = self.commit("Ambiguous")
        self.file.unlink()
        missing = self.commit("Gone")
        self.file.write_text("## Limits\nRestored")
        self.work["items"][0]["source"] = "service.md"
        self.save()
        for rev in [duplicate, missing]:
            row, = self.read_passage(rev)["passages"]
            self.assertIsNone(row["text"])
            self.assertEqual(row["citations"][0]["status"], "missing or ambiguous")
        self.assertEqual(self.run_cli("--at", original, "--passage", "service.md")[:2], (1, ""))
        self.assertEqual(self.run_cli("--at", "", "--passage", "service.md#limits")[:2], (1, ""))
        self.assertEqual(self.run_cli("--passage", "service.md")[0], 0)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_git_tree_spelling_preserves_the_recorded_citation(self):
        self.git("init")
        ref = "./service.md#limits"
        self.state["facts"]["limits"]["source"] = ref
        self.save()
        rev = self.commit("Relative citation")
        live = json.loads(self.run_cli("--passage", ref)[1])
        row, = self.read_passage(rev, ref)["passages"]
        self.assertEqual(row["source"], ref)
        self.assertEqual(row["citations"][0]["status"], "unchanged")
        self.assertEqual([row], live["passages"])
        read = loop.revision_reader(self.root, rev)[3]
        self.assertEqual(read("./service.md"), read("service.md"))
        with self.assertRaises(ValueError):
            read("folder/../service.md")
        with self.assertRaises(ValueError):
            project.source_text(self.root, "./NEXT.md", read)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_git_link_is_not_a_passage_and_local_link_cannot_replace_history(self):
        self.git("init")
        old = self.commit("Original")
        self.file.unlink()
        try:
            self.file.symlink_to("intent.md")
        except OSError as exc:
            self.skipTest(str(exc))
        linked = self.commit("Link")
        if not self.git("ls-tree", linked, "--", "service.md").startswith("120000"):
            self.skipTest("Git did not record a symbolic link")
        self.assertIn("Six slots", self.read_passage(old)["passages"][0]["text"])
        result = self.read_passage(linked)
        self.assertIsNone(result["passages"][0]["text"])
        self.assertIsNone(result["file_sha256"])
        self.assertEqual(self.run_cli("--passage", "service.md#limits")[:2], (1, ""))

    def test_choice_to_reveal_requires_a_specific_passage(self):
        with self.assertRaises(SystemExit):
            self.run_cli("--citations", "service.md", "--with-observations")
        with self.assertRaises(SystemExit):
            self.run_cli("--refresh", "--at", "HEAD")
        self.state["facts"]["limits"]["observed"] = None
        self.save()
        args = ("--passage", "service.md#limits")
        self.assertEqual(self.run_cli(*args)[0], 0)
        self.assertEqual(self.run_cli(*args, "--with-observations")[:2], (1, ""))

    def test_choose_a_passage_without_widening_affected_work(self):
        self.work["items"].append(dict(id="memo", title="Past check", source="service.md#other",
                                       evidence="service.md#limits", finish="Checked"))
        self.save()
        before = self.by_source("service.md#other")
        with patch("loop.capture", side_effect=AssertionError("Reading citations triggered intake")):
            status, out, err = self.run_cli("--citations", "service.md#other")
            self.assertEqual(status, 0, err)
            listing = json.loads(out)
            self.assertNotIn("Six slots", out)
            self.assertNotIn("approval", out)
            limits, other = listing["passages"]
            self.assertEqual(other["source"], "service.md#other")
            self.assertEqual([r["role"] for r in other["citations"]], ["observation", "source"])
            self.assertEqual([r["role"] for r in limits["citations"]], ["observation", "evidence"])
            self.assertEqual([r["status"] for r in limits["citations"]], ["unchanged", "unversioned"])
            status, out, err = self.run_cli("--passage", limits["source"])
            self.assertEqual(status, 0, err)
            chosen = json.loads(out)
            self.assertEqual(chosen["file_sha256"], listing["file_sha256"])
            row, = chosen["passages"]
            self.assertEqual(row["text"], "## Limits\nSix slots")
            self.assertEqual(len(row["text"].encode()), limits["bytes"])
            self.assertEqual(row["sha256"], row["citations"][0]["reviewed"])
            self.assertNotIn("reviewed", limits["citations"][0])
        self.assertEqual(self.by_source("service.md#other"), before)

    def test_edit_changes_file_and_only_the_affected_passage(self):
        def read(ref):
            status, out, err = self.run_cli("--passage", ref)
            self.assertEqual(status, 0, err)
            return json.loads(out)
        previous = read("service.md#limits")
        self.state["facts"]["second"] = dict(self.state["facts"]["other"])
        self.file.write_text("## Limits\nSix slots\n## Other\nY\n", encoding="utf8")
        self.state["facts"]["second"]["sha256"] = project.fingerprint(self.root, "service.md#other")
        self.rows["logging"]["basis"].append("second")
        self.save()
        current = read("service.md#limits")
        self.assertNotEqual(previous["file_sha256"], current["file_sha256"])
        self.assertEqual(previous["passages"], current["passages"])
        other = read("service.md#other")["passages"][0]
        self.assertEqual([c["status"] for c in other["citations"]], ["changed", "unchanged"])
        self.assertEqual(other["text"], "## Other\nY")
        self.file.write_text("## Limits\nOne\n## Limits\nTwo", encoding="utf8")
        for ref in ("service.md#limits", "service.md#other"):
            row = read(ref)["passages"][0]
            self.assertIsNone(row["text"])
            self.assertIsNone(row["sha256"])
            self.assertEqual(row["citations"][0]["status"], "missing or ambiguous")
        self.file.unlink()
        self.assertIsNone(read("service.md#other")["file_sha256"])

    def test_only_recorded_markdown_can_be_opened(self):
        (self.root / "uncited.md").write_text("Private", encoding="utf8")
        for name in ["uncited.md", "service.md", "service.md#service", "work.json",
                     "../service.md", "https://example.org/service.md", ".git/info.md"]:
            status, out, err = self.run_cli("--passage", name)
            self.assertEqual((status, out), (1, ""), err)
        self.work["items"][0]["source"] = "../service.md"
        self.save()
        self.assertEqual(self.run_cli("--passage", "../service.md")[:2], (1, ""))

    def test_citation_cannot_follow_a_link_to_an_unlisted_file(self):
        (self.root / "uncited.md").write_text("Private", encoding="utf8")
        self.file.unlink()
        try:
            self.file.symlink_to("uncited.md")
        except OSError as exc:
            self.skipTest(str(exc))
        for option in ("--passage", "--citations"):
            self.assertEqual(self.run_cli(option, "service.md#limits")[:2], (1, ""))

    def test_issue_lookup_follows_recorded_prerequisites_through_a_result(self):
        issue = "https://github.com/lossyrob/simplex/issues/2"
        comment = issue + "#issuecomment-7681494601"
        self.work["items"][0]["after"] = ["verify"]
        self.work["items"].extend([
            dict(id="archive", title="Repair", source=comment, finish="Check", evidence="service.md#limits"),
            dict(id="verify", title="Verify", source="intent.md", finish="Test", evidence="service.md#other",
                 after=["archive"]),
            dict(id="other", title="Unrelated", source=issue + "0", finish="Check", evidence="intent.md")])
        self.save()
        before = {f: f.read_bytes() for f in self.root.iterdir()}
        for link, match in ((issue, "fragment"), (comment, "exact")):
            view = self.by_source(link)
            repair, verify = view["recorded"]
            self.assertEqual(repair["via"], [dict(role="source", source=comment, match=match)])
            self.assertEqual(repair["evidence"], "service.md#limits")
            self.assertEqual(verify["via"], [dict(role="after", id="archive")])
            approval, = view["outstanding"]
            self.assertEqual(approval["via"], [dict(role="after", id="verify")])
            self.assertEqual(approval["wait"], "Ask owner")
        for link in (issue + "#issuecomment-1", "unrelated.md"):
            view = self.by_source(link)
            self.assertEqual((view["recorded"], view["outstanding"], view["goals"]), ([], [], []))
            self.assertIn("no permission", view["scope"])
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.iterdir()})

    def test_local_mentions_lead_to_reviewed_text_without_creating_dependencies(self):
        folder = self.root / "guide"
        folder.mkdir()
        note = folder / "trial.md"
        note.write_text("## Run\n[earlier](../reader.py) [again](.././reader.py)\n"
                        "[case](../reader.py#L4) [another](other.md#limits)\n"
                        "## Elsewhere\n[not selected](../outside.py)\n", encoding="utf8")
        ref = "guide/trial.md#run"
        self.state["facts"]["trial"] = dict(source=ref, observed="Earlier example",
                                            sha256=project.fingerprint(self.root, ref))
        self.rows["deploy"]["basis"].append("trial")
        self.save()
        before = self.plan()
        result = self.by_source("reader.py")
        self.assertEqual([result[k] for k in ("outstanding", "recorded", "goals")], [[], [], []])
        self.assertEqual(result["mentions"], [
            dict(role="mention", source="reader.py#L4", match="fragment", passage=ref,
                 label="case", status="unchanged"),
            dict(role="mention", source="reader.py", match="exact", passage=ref,
                 label="earlier", status="unchanged")])
        for other in ("Reader.py", "guide/reader.py", "outside.py", "other.md"):
            self.assertEqual(self.by_source(other)["mentions"], [])
        self.assertEqual(self.plan(), before)
        note.write_text("## Run\n[changed](../reader.py)\n", encoding="utf8")
        self.assertEqual(self.by_source("reader.py")["mentions"][0]["status"], "changed")
        note.unlink()
        result = self.by_source("reader.py")
        self.assertEqual(result["mentions"], [])
        self.assertIn(ref, result["unread_passages"])

    def test_a_local_link_does_not_open_its_target_or_register_incoming_work(self):
        task = dict(id="trial", title="Trial", source="intent.md", finish="Inspect", evidence="notes.md")
        self.work["items"].append(task)
        self.save()
        path = self.root / "notes.md"
        path.write_text("[here](#start) [direct](./next.md#child) [nested](a/../next.md#child)\n"
                        "[escape](../next.md) [absolute](/next.md) ![image](next.md)\n"
                        "[similar](next.md.bak) [web](https://github.com/lossyrob/simplex/issues/9)\n", encoding="utf8")
        (self.root / "next.md").write_bytes(b"\xff")
        self.assertEqual(self.by_source("next.md#parent")["mentions"], [])
        lead, = self.by_source("next.md")["mentions"]
        self.assertEqual((lead["label"], lead["status"]), ("direct", "unversioned"))
        self.assertEqual(self.by_source("notes.md#start")["mentions"][0]["label"], "here")
        incoming = self.incoming(dict(url="https://github.com/lossyrob/simplex/issues/9", body=""))
        self.assertEqual(incoming["leads"][0]["exact_mentions"][0]["label"], "web")

    def test_unreadable_markdown_does_not_hide_other_local_leads(self):
        self.work["items"].append(dict(id="reference", title="Trial", source="notes.md",
                                       finish="Inspect", evidence="unreadable.md"))
        self.save()
        (self.root / "unreadable.md").write_bytes(b"\xff")
        (self.root / "notes.md").write_text(
            "[try](next.md) [query](next.md?raw=true) [skip](file:next.md)", encoding="utf8")
        result = self.by_source("next.md")
        self.assertEqual([m["label"] for m in result["mentions"]], ["try"])
        self.assertIn("unreadable.md", result["unread_passages"])

    def test_mentions_are_scoped_leads_even_when_a_decision_is_due(self):
        issue = "https://example.org/issues/6"
        comment = issue + "#issuecomment-42"
        task, path = self.decision_source()
        task["brief"]["kind"] = "now"
        self.save()
        path.write_text(f"[outside]({issue}0)\n## Plan\n[report]({comment}) [again]({comment})\n"
                        f"## Notes\n[untracked]({issue})\n", encoding="utf8")
        self.assertTrue(self.lookup()["decision_due"])
        before = {f: f.read_bytes() for f in self.root.iterdir()}
        for link, match in ((issue, "fragment"), (comment, "exact")):
            view = self.by_source(link)
            self.assertEqual((view["outstanding"], view["recorded"], view["goals"]), ([], [], []))
            self.assertEqual(view["mentions"], [dict(role="mention", source=comment, match=match,
                label="report", passage="cost.md#plan", status="changed")])
        for link in (issue + "0", issue + "#issuecomment-4", "https://example.org/issues/1"):
            self.assertEqual(self.by_source(link)["mentions"], [])
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.iterdir()})
        path.unlink()
        self.assertEqual(self.by_source(comment)["mentions"], [])

    def test_mentions_in_task_evidence_keep_their_own_scope_and_missing_status(self):
        link = "https://example.org/issues/2#follow-up"
        path = self.root / "receipt.md"
        path.write_text(f"## Check\n[Windows]({link})\n## Other\n[Another]({link}2)\n", encoding="utf8")
        self.work["items"].append(dict(id="check", title="Check", source="intent.md", finish="Run",
                                       evidence="receipt.md#check"))
        self.save()
        view = self.by_source(link)
        self.assertFalse(view["recorded"] or view["outstanding"] or view["goals"])
        mention, = view["mentions"]
        self.assertEqual(mention["status"], "unversioned")
        self.assertEqual(mention["passage"], "receipt.md#check")
        self.assertEqual(self.by_source(link + "2")["mentions"], [])
        path.write_text("## Check\n## Check\n", encoding="utf8")
        self.assertEqual(self.by_source(link)["unread_passages"], ["receipt.md#check"])

    def test_a_second_observation_cannot_clear_an_older_reading_of_a_mention(self):
        url = "https://example.org/issues/6"
        self.file.write_text(f"## Limits\n[issue]({url})\n## Other\nX\n", encoding="utf8")
        facts = self.state["facts"]
        facts["fresh"] = dict(facts["limits"], sha256=project.fingerprint(self.root, "service.md#limits"))
        self.rows["rollback"]["basis"] = ["fresh"]
        for order in (facts, dict(reversed(facts.items()))):
            self.state["facts"] = order
            self.save()
            mention, = self.by_source(url)["mentions"]
            self.assertEqual(mention["status"], "changed")
            self.assertEqual(self.plan()["facts"]["fresh"]["status"], "unchanged")

    def test_whole_thread_mention_does_not_expand_direct_matches(self):
        issue = "https://example.org/issues/6"
        self.file.write_text(f"## Limits\n[issue]({issue})\n## Other\nX\n", encoding="utf8")
        self.state["facts"]["limits"]["sha256"] = project.fingerprint(self.root, "service.md#limits")
        self.work["items"].append(dict(id="repair", title="Fix", source=issue, finish="OK", evidence="intent.md"))
        self.save()
        view = self.by_source(issue + "#comment")
        self.assertEqual([row["id"] for row in view["recorded"]], ["repair"])
        self.assertEqual((view["outstanding"], view["goals"]), ([], []))
        mention, = view["mentions"]
        self.assertEqual((mention["match"], mention["status"]), ("whole", "unchanged"))

    def test_one_link_can_need_action_later_or_only_a_fact(self):
        url = "https://github.com/lossyrob/simplex/issues/19"
        task = self.work["items"][0]
        task.update(source=url, question="Is this covered?", brief=dict(
            kind="later", summary="Check", context="Order", judgment="Scope",
            recommendation="Ask", alternative="Reprint", revisit="Old trigger"))
        for kind in ["later", "now", "info"]:
            task["brief"]["kind"] = kind
            if kind == "info":
                task.pop("question")
                task["brief"] = dict(kind=kind, summary="Check", context="Order", judgment="Scope",
                                     revisit="When an order arrives")
            self.save()
            view, = self.by_source(url)["outstanding"]
            self.assertEqual(view["attention"], kind)
            self.assertEqual(view["decision_due"], kind == "now")
            self.assertEqual(view["wait"], task["wait"])
            self.assertEqual(view.get("revisit"), "When an order arrives" if kind == "info" else None)
            incoming, = self.incoming(dict(url=url, body=""))["leads"]
            self.assertEqual(incoming["outstanding"], [view])
        task.pop("wait")
        task["evidence"] = "intent.md"
        self.save()
        closed, = self.by_source(url)["recorded"]
        for field in ("wait", "question", "attention", "decision_due", "revisit"):
            self.assertNotIn(field, closed)

    def test_source_lookup_distinguishes_whole_file_from_decision_scope(self):
        task, _ = self.decision_source()
        self.state["briefs"]["approval"].append("other")
        self.work["items"].append(dict(id="prepare", title="Preparation", source="intent.md",
                                       finish="Review", evidence="service.md"))
        self.save()
        self.file.write_text("## Limits\nSix slots\n## Other\nWithdrawn\n", encoding="utf8")
        view = self.by_source("service.md#other")
        self.assertEqual([goal["id"] for goal in view["goals"]], ["logging"])
        previous, = view["recorded"]
        self.assertEqual(previous["via"], [dict(role="evidence", source="service.md", match="whole")])
        decision, = view["outstanding"]
        self.assertEqual(decision["via"], [dict(role="decision", source="service.md#other", match="exact",
                                               status="changed")])
        self.assertEqual(decision["wait"], task["wait"])
        self.assertFalse(decision["decision_due"])
        self.assertEqual(decision["attention"], "later")
        self.assertIn("service.md#other (changed)", decision["recheck"][0])
        self.assertNotIn("Start small", str(view))
        self.assertNotIn("120 minutes", str(view))
        self.file.unlink()
        decision, = self.by_source("service.md#other")["outstanding"]
        self.assertEqual(decision["via"][0]["status"], "missing or ambiguous")

    def test_source_lookup_keeps_multiple_connections_without_duplicating_tasks(self):
        view = self.by_source("service.md#limits")
        self.assertEqual([goal["id"] for goal in view["goals"]], ["deploy", "rollback"])
        self.assertEqual(view["goals"][0]["via"][0]["role"], "basis")
        self.assertEqual(view["outstanding"][0]["via"], [dict(role="goal", id="deploy")])
        self.assertEqual(self.by_source("service.md#other")["outstanding"], [])
        view = self.by_source("intent.md", readme_review="Check new terms")
        self.assertTrue(all(goal["via"][0]["role"] == "intent" for goal in view["goals"]))
        task, = view["outstanding"]
        self.assertEqual([link["role"] for link in task["via"]], ["source", "goal"])
        self.assertEqual(task["recheck"], ["- Check new terms"])

    def test_source_lookup_rejects_a_fragment_without_a_resource(self):
        for ref in ("", "   ", "#limits"):
            with patch("loop.capture", return_value=b'{"passages":[],"untriaged":[]}'):
                status, out, err = self.run_cli("--source", ref)
            self.assertEqual((status, out), (1, ""))
            self.assertIn("Supply a file or URL", err)

    def test_lookup_follows_cited_section_boundaries_in_both_directions(self):
        self.file.write_text("# Service\n## Limits\n### Slots\nSix\n## Other\nX\n", encoding="utf8")
        task = self.work["items"][0]
        task["source"] = "service.md#slots"
        self.save()
        child = self.by_source("service.md#slots")
        self.assertEqual([g["id"] for g in child["goals"]], ["deploy", "rollback"])
        parent = self.by_source("service.md#limits")
        self.assertIn(dict(role="source", source="service.md#slots", match="child"), parent["outstanding"][0]["via"])
        self.assertFalse(self.by_source("service.md#other")["outstanding"])
        # The exact recorded address can still be found, but do not guess a parent.
        self.file.write_text("# Service\n## Limits\n### Slots\n## Other\n### Slots\n", encoding="utf8")
        self.assertFalse(self.by_source("service.md#slots")["goals"])
        self.assertFalse(self.by_source("service.md#other")["outstanding"])

    def test_fenced_examples_cannot_resolve_duplicate_or_truncate_a_citation(self):
        ref = "service.md#limits"
        task = dict(id="result", evidence=ref)
        for marker, close in [("```", "```"), ("  ~~~", "~~~~  "), ("````", "````"), ("~~~", "")]:
            with self.subTest(marker=marker, close=close):
                example = marker + "md\n## Limits\n# Demonstration\n" + close
                body = "## Limits\nActual.\n" + example + "\n"
                if close:
                    body += "Still here.\n"
                text = body + ("## Other\nLater.\n" if close else "")
                self.file.write_text(text, encoding="utf8")
                self.assertIsNone(project.evidence_warning(self.root, task))
                self.assertEqual(project.source_text(self.root, ref), body.rstrip())
                missing = text.replace("## Limits", "## Revised", 1)
                self.assertIsNone(project.source_text(self.root, ref, lambda _: missing))
                self.file.write_text(missing, encoding="utf8")
                self.assertIn("Missing or ambiguous", project.evidence_warning(self.root, task))

    def test_unavailable_evidence_section_blocks_publication_and_remains_a_record(self):
        evidence = "service.md#limits"
        task = self.work["items"][0]
        task["after"] = ["prepare"]
        self.work["items"].extend([
            dict(id="prepare", title="Preparation", source="intent.md", finish="Review", evidence=evidence),
            dict(id="remote", title="External review", source="intent.md", finish="Review",
                 evidence="https://example.org/record.md#limits"),
        ])
        self.save()

        baseline = self.file.read_text(encoding="utf8")
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        handoffs = [self.root / name for name in ("NEXT.md", "simplex.html")]
        saved = [path.read_bytes() for path in handoffs]
        for body in (baseline.replace("## Limits", "## Capacity"), baseline + "\n## Limits\nDuplicate\n"):
            with self.subTest(body=body):
                self.file.write_text(body, encoding="utf8")
                warning = f"Missing or ambiguous evidence section for prepare: {evidence}"
                for args in ((), ("--refresh",)):
                    status, output, err = self.run_cli(*args)
                    self.assertEqual((status, output), (1, ""))
                    self.assertIn(warning, err)
                    self.assertEqual([path.read_bytes() for path in handoffs], saved)
                result = self.lookup("prepare")["task"]
                self.assertEqual(result["evidence"], evidence)
                self.assertEqual(result["evidence_warning"], warning)
                resumed = self.lookup()
                self.assertEqual(resumed["task"]["wait"], "Ask owner")
                prerequisite, = resumed["prerequisites"]
                self.assertEqual(prerequisite["evidence"], evidence)
                self.assertEqual(prerequisite["evidence_warning"], warning)
                self.assertNotIn("evidence_warning", self.lookup("remote")["task"])

                recorded, = self.by_source(evidence)["recorded"]
                self.assertEqual(recorded["evidence_warning"], warning)
                link, = recorded["via"]
                self.assertEqual(link, dict(role="evidence", source=evidence, match="exact", status="unavailable"))
                status, output, err = self.run_cli("--passage", evidence)
                self.assertEqual(status, 0, err)
                passage, = json.loads(output)["passages"]
                self.assertIsNone(passage["text"])
                self.assertEqual(passage["citations"][-1]["status"], "missing or ambiguous")

        self.file.write_text(baseline.replace("## Limits", "## Limits!"), encoding="utf8")
        status, _, err = self.run_cli("--refresh")
        self.assertEqual(status, 0, err)
        self.assertEqual(self.run_cli()[0], 0)
        self.assertNotIn("evidence_warning", self.lookup("prepare")["task"])
        self.assertNotIn("evidence_warning", self.lookup()["prerequisites"][0])
        recorded, = self.by_source(evidence)["recorded"]
        self.assertNotIn("evidence_warning", recorded)

    def test_read_only_lookup_recomputes_advice_and_matches_current_search_data(self):
        task, path = self.decision_source()
        task["after"] = ["prepare"]
        self.work["items"].append(dict(id="prepare", title="Preparation", source="intent.md",
                                       finish="Review", evidence="service.md#other"))
        self.save()
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        self.assertIn("`approval`", (self.root / "NEXT.md").read_text(encoding="utf8"))
        path.write_text("## Plan\n240 minutes\n", encoding="utf8")
        before = {f: f.read_bytes() for f in self.root.iterdir()}
        view = self.lookup()
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.iterdir()})
        self.assertFalse(view["decision_due"])
        self.assertEqual(view["goals"], ["deploy"])
        self.assertEqual(view["prerequisites"][0]["evidence"], "service.md#other")
        current = view["task"]
        self.assertEqual(current["brief"], {"kind": "later"})
        self.assertEqual(current["wait"], task["wait"])
        self.assertIn("cost.md#plan (changed)", current["recheck"][0])
        self.assertNotIn("120 minutes", str(view))
        self.assertEqual(self.run_cli("--refresh")[0], 0)
        page = (self.root / "simplex.html").read_text(encoding="utf8")
        data = json.loads(page.split('id="data">')[1].split("</script>")[0])
        self.assertEqual(data["now"]["items"]["approval"], current)
        path.write_text("## Plan\n120 minutes\n", encoding="utf8")
        self.assertEqual(self.lookup()["task"]["brief"], task["brief"])

    def test_independent_condition_withdraws_only_the_options(self):
        task, path = self.decision_source()
        task["brief"]["kind"] = "now"
        self.state["briefs"]["approval"].append("other")
        self.save()
        self.file.write_text("## Limits\nSix slots\n## Other\nWithdrawn\n", encoding="utf8")
        view = self.lookup()
        self.assertTrue(view["decision_due"])
        self.assertEqual(view["task"]["checked_sources"], [
            dict(source="cost.md#plan", status="unchanged"), dict(source="service.md#other", status="changed")])
        self.assertIn("service.md#other", view["task"]["recheck"][0])
        self.assertEqual(view["task"]["brief"], {"kind": "now"})
        self.assertEqual(view["task"]["question"], task["question"])
        self.assertIn("Start small", task["brief"].values())
        path.unlink()
        self.assertIn("missing or ambiguous", self.lookup()["task"]["recheck"][0])

    def test_incoming_and_commitment_checks_reach_the_lookup(self):
        self.decision_source()
        self.file.write_text("## Other\nX\n", encoding="utf8")
        view = self.lookup(readme_review="Check new terms")
        self.assertIn("service.md#limits", view["task"]["recheck"][0])
        self.assertEqual(view["task"]["recheck"][1], "- Check new terms")
        self.assertNotIn("Start small", str(view))

    def test_closed_task_is_evidence_and_unknown_id_has_no_output(self):
        task, _ = self.decision_source()
        task.pop("wait")
        task["evidence"] = "intent.md"
        self.save()
        view = self.lookup()
        self.assertFalse(view["decision_due"])
        self.assertEqual(view["task"]["evidence"], "intent.md")
        self.assertNotIn("brief", view["task"])
        self.assertNotIn("question", view["task"])
        for key in ("", "missing"):
            status, out, err = self.run_cli("--task", key)
            self.assertEqual((status, out), (1, ""))
            self.assertIn("Unknown project task", err)

    def test_uncovered_commitment_and_unconnected_task(self):
        self.rows["deploy"]["basis"] = []
        self.save()
        self.assertEqual(self.plan()["rows"][0]["kind"], "Missing evidence")
        self.rows["deploy"]["work"] = []
        self.save()
        with self.assertRaisesRegex(ValueError, "Connect outstanding work"):
            self.plan()

    def test_changed_intent_reaches_all_and_missing_claim_does_not_clear_wait(self):
        (self.root / "intent.md").write_text("No rollback", encoding="utf8")
        self.assertEqual(len(self.plan()["order"]), 3)
        self.state["facts"]["intent"]["sha256"] = project.fingerprint(self.root, "intent.md")
        self.rows["deploy"].pop("gap")
        self.rows["deploy"].pop("step")
        self.save()
        self.assertEqual(self.plan()["order"], [])
        self.assertEqual(self.plan()["outstanding"], ["approval"])

    def test_reject_unsafe_or_ambiguous_references(self):
        for name in ("../secret", "simplex.html", "NEXT.md"):
            with self.assertRaises(ValueError):
                project.fingerprint(self.root, name)
        self.file.write_text("## Limits\nA\n## Limits\nB\n", encoding="utf8")
        self.assertIsNone(project.fingerprint(self.root, "service.md#limits"))
        for field, bad in [("basis", ["unknown"]), ("work", ["unknown"]), ("basis", ["intent"])]:
            with self.subTest(field=field):
                state = deepcopy(self.state)
                state["commitments"]["deploy"][field] = bad
                with self.assertRaises(ValueError):
                    project.derive(state, self.state["facts"], {"approval": {}}, [])
