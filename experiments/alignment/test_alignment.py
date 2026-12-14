import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import probe_pending
from impact import HERE, load, read_rows, review
from replay import ROOT, assess, read_json, route, run


class ArchiveTests(unittest.TestCase):
    def test_saved_draft_applies_with_autocrlf_enabled(self):
        if not shutil.which("git") or subprocess.run(
            ["git", "cat-file", "-e", probe_pending.PENDING], cwd=ROOT,
            capture_output=True,
        ).returncode:
            self.skipTest("Pending projection requires the pinned Git object")
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.autocrlf",
            GIT_CONFIG_VALUE_0="true",
        ):
            probe_pending.snapshot(probe_pending.PENDING, Path(tmp))
            draft = (Path(tmp) / probe_pending.TRIAL / "proposed.patch").read_bytes()
            self.assertNotIn(b"\r\n", draft)
            subprocess.run(["git", "apply", "--check", "-"], cwd=tmp, check=True,
                           input=draft)


class RedirectedOutputTests(unittest.TestCase):
    def capture(self, folder, *command):
        return subprocess.check_output(
            [sys.executable, "-B", *command], cwd=folder,
            env=dict(os.environ, PYTHONIOENCODING="cp1252"),
        ).decode("utf-8")

    def test_reports_survive_a_legacy_pipe_encoding(self):
        for command in [("impact.py",), ("replay.py",), ("replay.py", "--baseline")]:
            with self.subTest(command=command):
                report = json.loads(self.capture(HERE, *command))
                cases = report if command[0] == "impact.py" else report["comparisons"]
                self.assertIn("→", cases["credential"]["questions_before"]["probe"])

    def test_patch_survives_a_non_ascii_edit(self):
        # The saved patch happens to be ASCII. Change only the proposed wording.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "experiments", root / "experiments",
                            ignore=shutil.ignore_patterns("__pycache__"))
            folder = root / "experiments" / "alignment"
            claims = read_json("claims.json")["claims"]
            opening = next(c["anchor"] for c in claims if c["id"] == "opening")
            (folder / "original.txt").write_text(opening + "\n", encoding="utf-8")
            edits = read_json("edits.json")
            edits["opening"]["replacement"] = "Intent → design."
            (folder / "edits.json").write_text(json.dumps(edits), encoding="utf-8")
            self.assertIn("+Intent → design.\n", self.capture(folder, "replay.py", "--historical", "--diff"))


class ImpactTests(unittest.TestCase):
    def setUp(self):
        self.model = load()
        self.event, self.old = read_rows(HERE / "arrivals.ndjson")

    def test_unlisted_candidate_reaches_fleet_without_changing_inputs(self):
        original = copy.deepcopy(self.model)
        event = dict(self.event, id="never-seen")
        result = review(self.model, [self.old, event])
        self.assertEqual(self.model, original)
        fleet, pair = result["closed"], result["pair"]
        self.assertEqual((fleet["before"], fleet["if_included"]), ("entailed", "conflict"))
        self.assertEqual(fleet["direct_conflicts"], {"inventory": ["never-seen"]})
        self.assertEqual(fleet["scope_mismatch"], [self.old["id"]])
        self.assertEqual(pair["candidates"], [])
        self.assertEqual(pair["if_included"], "entailed")

    def test_status_can_stay_open_as_the_question_changes(self):
        fleet = review(self.model, [self.event])["fleet"]
        self.assertEqual((fleet["before"], fleet["if_included"]), ("open", "open"))
        self.assertNotEqual(fleet["questions_before"], fleet["questions_after"])

    def test_remaining_conditions_survive_omitting_the_prompt(self):
        fleet = next(c for c in self.model["checks"] if c["id"] == "fleet")
        del fleet["ask"]
        result = review(self.model, [self.event])["fleet"]
        self.assertEqual(result["questions_before"], result["questions_after"])
        self.assertEqual(result["sufficient_before"], ["not extra", "rest_ok"])
        self.assertEqual(result["sufficient_after"], ["rest_ok"])
        control = review(self.model, [self.old])["fleet"]
        self.assertEqual(control["sufficient_before"], control["sufficient_after"])

    def test_unrelated_conflict_does_not_poison_delivery(self):
        arrivals = [dict(self.event, id="yes", expr="token"), dict(self.event, id="no", expr="not token")]
        self.assertEqual(review(self.model, arrivals)["closed"]["if_included"], "entailed")

    def test_new_observation_can_connect_another_in_either_order(self):
        a = dict(self.event, id="link", expr="extra or token")
        b = dict(self.event, id="report", expr="not token")
        first = review(self.model, [a, b])
        self.assertEqual(first["closed"]["if_included"], "conflict")
        self.assertEqual(first["closed"]["direct_conflicts"], {})
        self.assertEqual(first, review(self.model, [b, a, b]))

    def test_never_promote_an_unscoped_or_conflicting_receipt(self):
        for changed in ({"scope": {}}, {"source": ""}, {"kind": "promise"}, {"expr": "not extra"}):
            with self.assertRaises(ValueError):
                review(self.model, [self.event, dict(self.event, **changed)])


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.events = read_rows(HERE / "arrivals.ndjson")
        self.notes = read_rows(HERE / "contributions.ndjson")
        self.routing = read_json("routing.json")
        self.claims = read_json("claims.json")["claims"]
        self.edits = read_json("edits.json")
        # Exercise the original anchors even after an operator accepts a patch.
        self.text = "\n\n".join(c["anchor"] for c in self.claims)

    def test_live_passages_still_locatable(self):
        live = (ROOT / "README.md").read_text(encoding="utf-8")
        report, _ = run(live, self.events, live=True)
        self.assertEqual([p["claim"] for p in report["passages"] if p["state"] == "locate"], [])

    def test_original_input_is_the_readme_at_09b36ce(self):
        original = (HERE / "original.txt").read_text(encoding="utf-8")
        self.assertEqual(hashlib.sha256(original.encode()).hexdigest(),
                         "ab1285aae08acd476b56d29808befefdbb9dafc5d421a342e1e453158b46910a")

    def test_reviewed_opening_can_still_be_challenged(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        current, _ = run(text, self.events, live=True)
        rows = {r["claim"]: r for r in current["passages"]}
        self.assertEqual(rows["opening"]["state"], "present")
        held, _ = run(text, self.events, [dict(id="later", corrects="c01")], live=True)
        self.assertEqual([r["claim"] for r in held["passages"] if r["state"] == "review"],
                         ["opening"])
        changed, _ = run(text + "\nOther text.\n", self.events, live=True)
        self.assertIn("readme_review", changed)
        self.assertEqual(current["passages"], changed["passages"])

    def test_grouped_review_and_unseen_receipt(self):
        extra = dict(self.notes[0], id="new")
        signals, pending = route(self.notes + self.notes + [extra], self.routing)
        self.assertEqual(signals["catalog.selection"], {"c02", "c03"})
        self.assertEqual(pending, ["new"])
        with self.assertRaises(ValueError):
            route(self.notes + [dict(self.notes[0], note="changed")], self.routing)

    def test_correction_reopens_only_its_dependents(self):
        base, _ = run(self.text, self.events)
        note = dict(id="c06", note="Recheck the inventory.", source="trial")
        ordinary, original = run(self.text, self.events, [note])
        self.assertEqual(ordinary["passages"], base["passages"])
        correction = dict(note, corrects="c02")
        trial, patch = run(self.text, self.events, [correction])
        self.assertEqual(trial["untriaged"], ["c06"])
        self.assertEqual(trial["comparisons"], base["comparisons"])
        self.assertEqual((trial, patch), run(self.text, self.events, [correction] * 2))
        self.assertIn(self.edits["opening"]["replacement"], patch)
        for old, row in zip(base["passages"], trial["passages"]):
            if old["claim"] in ("selection-example", "selection-summary"):
                self.assertIn(self.edits[old["claim"]]["replacement"], original)
                self.assertNotIn(self.edits[old["claim"]]["replacement"], patch)
                self.assertEqual(row["state"], "review")
                self.assertEqual(row["without_correction"], old)
                self.assertEqual(row["challenges"], {"c06": "c02"})
            else:
                self.assertEqual(row, old)

    def test_existing_wording_is_flagged_without_rolling_it_back(self):
        signals, _ = route(self.notes, self.routing)
        _, text = assess(self.text, self.claims, self.edits, signals,
                         review(load(), self.events))
        report, patch = run(text, self.events, [dict(id="c06", corrects="c03")])
        self.assertFalse(patch)
        held = [p for p in report["passages"] if p.get("challenges")]
        self.assertEqual(len(held), 2)
        self.assertTrue(all(p["without_correction"]["state"] == "present" for p in held))

    def test_unchanged_wording_can_need_review_too(self):
        report, _ = run(self.text, self.events, [dict(id="c06", corrects="c05")])
        held = [p for p in report["passages"] if p.get("challenges")]
        self.assertEqual([p["claim"] for p in held], ["combinations"])
        self.assertEqual(held[0]["without_correction"]["state"], "retain")

    def test_broken_route_does_not_hide_a_challenged_edit(self):
        signals, _ = route(self.notes, self.routing)
        signals.pop("catalog.selection")
        rows, proposed = assess(self.text, self.claims, self.edits, signals,
                                review(load(), self.events), {"c06": "c02"})
        self.assertEqual([p["claim"] for p in rows if p.get("challenges")],
                         ["selection-example", "selection-summary"])
        self.assertNotIn(self.edits["selection-example"]["replacement"], proposed)

    def test_unknown_target_remains_pending_and_invalid_corrections_fail(self):
        trial, _ = run(self.text, self.events, [dict(id="new", corrects="unknown")])
        self.assertEqual(trial["untriaged"], ["new"])
        self.assertFalse(any(p.get("challenges") for p in trial["passages"]))
        for note in [{}, dict(id="new", corrects="new"), dict(id="new", corrects=[])]:
            with self.assertRaises(ValueError):
                run(self.text, self.events, [note])

    def test_candidate_friction_does_not_rewrite_evidence_selection(self):
        rows, patch = assess(self.text, self.claims, self.edits,
                             {"catalog.candidates": {"c05"}}, review(load(), []))
        self.assertEqual([r["claim"] for r in rows if r["state"] != "unchanged"],
                         ["combinations"])
        self.assertIn("retain", [r["state"] for r in rows])
        self.assertEqual(patch, self.text)

    def test_baseline_vs_new_and_replay(self):
        baseline, first = run(self.text, [])
        trial, update = run(self.text, self.events)
        self.assertEqual((trial, update), run(self.text, self.events[::-1] + self.events))
        control, unchanged = run(self.text, [self.events[1]])
        self.assertEqual((baseline["passages"], first), (control["passages"], unchanged))
        self.assertEqual([r["claim"] for r in baseline["passages"] if r["state"] == "propose"],
                         ["opening"])
        self.assertEqual({r["claim"] for r in trial["passages"] if r["state"] == "propose"},
                         {"opening", "selection-example", "selection-summary"})
        self.assertFalse(trial["untriaged"])
        self.assertNotEqual(first, update)

    def test_unrelated_changes_create_no_new_edit(self):
        unrelated = dict(self.events[0], id="other", expr="token")
        baseline, first = run(self.text, [])
        changed, second = run(self.text, [unrelated])
        self.assertEqual(changed["comparisons"]["credential"]["scope_mismatch"], ["other"])
        self.assertEqual(changed["passages"], baseline["passages"])
        self.assertEqual(first, second)

    def test_no_claim_of_success_if_the_pair_is_also_challenged(self):
        other = dict(self.events[0], id="another", expr="not serve_B")
        _, patch = run(self.text, self.events + [other])
        self.assertNotIn("README alignment trial", patch)

    def test_recheck_proposal_without_writing_to_disk(self):
        signals, _ = route(self.notes, self.routing)
        _, proposed = assess(self.text, self.claims, self.edits, signals,
                             review(load(), self.events))
        for claim in self.claims:
            if claim["id"] not in self.edits:
                self.assertIn(claim["anchor"], proposed)
        result, patch = run(proposed, self.events)
        self.assertFalse(patch)
        self.assertEqual(sum(r["state"] == "present" for r in result["passages"]), 3)

    def test_missing_or_ambiguous_anchor_does_not_guess(self):
        anchor = self.claims[0]["anchor"]
        for text in (self.text.replace(anchor, ""), self.text + anchor):
            self.assertEqual(run(text, [])[0]["passages"][0]["state"], "locate")

    def test_minimum_version_is_part_of_the_anchor(self):
        rows = run(self.text.replace("Python 3.9", "Python 3.10"), [])[0]["passages"]
        self.assertEqual([r["claim"] for r in rows if r["state"] == "locate"], ["run"])


if __name__ == "__main__":
    unittest.main()
