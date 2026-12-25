"""Check archived observations offline. No access to upstream, GitHub or a browser."""
import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).parent / "pending"


def data(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def helper(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    target = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target)
    return target


class Pending(unittest.TestCase):
    def test_old_warning(self):
        screen = helper("check")
        self.assertEqual(screen.screen("expect(x).toBe(true);\n  expect(page.isClosed());"),
                         [(2, "expect(page.isClosed());")])
        for record in data("reviews").values():
            old, new = record["trees"]
            self.assertEqual(record["advisory"], screen.notice(old, new))
            for tree in (old, new):
                self.assertEqual(tree["hits"], [["ui-tests/test/notebook.spec.ts", 176,
                                                 "expect(page.isClosed());"]])
            self.assertEqual(record["readers"]["ordinary"]["mail"], [])
            self.assertEqual(record["readers"]["screen"]["mail"], ["check.txt"])

    def test_advice_is_a_separate_source(self):
        visits = data("returns")["visits"]
        self.assertEqual([(r["revision"], r["through"]) for r in visits],
                         [(12, 24), (13, 26), (16, 32), (18, 34)])
        self.assertEqual(sorted(t["revision"] for v in visits for t in v["new"]),
                         list(range(10, 19)))
        self.assertEqual(sum(v["wrapper"]["attempts"] for v in visits), 75)
        self.assertIn("#7930 covers the file editor", visits[2]["outgoing"])
        self.assertNotIn("#6322", str([v["new"] for v in visits[:3]]))
        self.assertEqual(data("reviews")["7930"]["readers"]["project"]["mail"],
                         ["check.txt", "maintenance.md"])

    def test_editor_counterexample(self):
        cases = data("browser")
        self.assertEqual(len(cases), 6)
        changes = [row for row in cases if row[-2] != row[-1]]
        self.assertEqual(changes, [["Hide rule removed", True, 0, 8, True, False]])
        self.assertEqual(cases[2][-2:], [True, True])
        self.assertEqual(cases[-1][-2:], [False, False])

    def test_pair_and_historical_repair(self):
        module = helper("pair")
        evidence = data("pair")
        rows = evidence["observations"]
        self.assertEqual(set(evidence["command_files"]) & set(evidence["test_files"]),
                         {"ui-tests/test/tree.spec.ts"})
        self.assertEqual(evidence["repair_files"], [module.SPEC])
        self.assertIsNone(rows["command"]["selector"])
        for case in ("test", "repair", "land", "release"):
            self.assertIs(rows[case]["equal"], True)
        for case in ("combined", "update", "before_repair"):
            self.assertTrue(rows[case]["literal_present"])
            self.assertFalse(rows[case]["equal"])
            self.assertEqual(rows[case]["menu"], rows["command"]["menu"])
            self.assertEqual(rows[case]["selector"], rows["test"]["selector"])
        menu = ("export const createNewTerminal = 'filebrowser:create-new-terminal';\n"
                "commands.execute('terminal:create-new');\n"
                "const baseCommands = [CommandIDs.createNewTerminal, 'console:create'];")
        spec = "page.click('.lm-Menu [data-command=\"terminal:create-new\"]')"
        result = module.extract(menu, spec)
        self.assertTrue(result["literal_present"])
        self.assertFalse(result["equal"])

    def test_ci_before_correction(self):
        rows = data("pair")["observations"]
        attempts = data("jobs")
        self.assertEqual(len(attempts), 5)
        fixed = attempts[4]
        self.assertEqual(fixed["head_sha"], rows["repair"]["revision"])
        self.assertEqual(fixed["run_attempt"], 1)
        self.assertEqual(fixed["conclusion"], "success")
        self.assertEqual({j["name"] for j in fixed["jobs"]},
                         {"ui-tests (chromium)", "ui-tests (firefox)"})
        for job in fixed["jobs"]:
            self.assertEqual(job["conclusion"], "success")
            steps = {s["name"]: s["conclusion"] for s in job["steps"]}
            self.assertEqual(steps["Test"], "success")
            self.assertEqual(steps["Update snapshots"], "skipped")
        self.assertEqual(max(j["completed_at"] for j in fixed["jobs"]), "2026-09-22T11:57:11Z")
        for index, role in [(0, "command"), (2, "test"), (3, "update")]:
            run = attempts[index]
            self.assertEqual(run["head_sha"], rows[role]["revision"])
            self.assertEqual(run["run_attempt"], 1)
            self.assertEqual({j["name"] for j in run["jobs"]},
                             {"ui-tests (chromium)", "ui-tests (firefox)"})
            for job in run["jobs"]:
                if role == "update":
                    step, = [s for s in job["steps"] if s["name"] == "Test"]
                    self.assertEqual(step["conclusion"], "failure")
                    self.assertEqual(job["conclusion"], "cancelled")
                    self.assertLess(step["completed_at"], job["completed_at"])
                    self.assertLess(job["completed_at"], "2026-09-22T11:42:18Z")
                else:
                    self.assertEqual(job["conclusion"], "success")
                    self.assertLess(job["completed_at"], "2026-09-17T09:40:13Z")

    def test_assigned_changes(self):
        drafts = data("drafts")["drafts"]
        self.assertEqual([len(drafts[k]["mail"]) for k in ("ordinary", "message", "both")],
                         [0, 1, 2])
        for key, item in drafts.items():
            patch = item["patch"]
            self.assertIn("filebrowser:toggle-file-filter", patch)
            self.assertGreaterEqual(patch.count(".jp-Toolbar-micro"), 2)
            self.assertEqual('data-command="terminal:create-new"' in patch, key == "both")
            self.assertNotIn("notebook.spec.ts", patch)
        applies = data("applies")
        self.assertEqual(len({(a["arm"], a["revision"]) for a in applies}), 12)
        self.assertTrue(all(a["whole"] and a["terminal"] for a in applies))

    def test_direct_imports(self):
        scan = helper("builder")
        source = "require('path');require('pkg/js');require('@org/missing/lib');"
        self.assertEqual(list(scan.unmatched({"devDependencies": {"pkg": "1"}}, source)),
                         [(1, "@org/missing")])
        result = data("builder")
        self.assertEqual(result["revisions"], 202)
        visits = result["visits"]
        self.assertEqual(len(visits), 57)
        alerts = [row for row in visits if "@jupyterlab/builder" in str(row["hits"])]
        self.assertEqual(len(alerts), 1)
        self.assertTrue(alerts[0]["commit"].startswith("08dfa778"))
        self.assertEqual(sum("html-webpack-plugin" in str(r["hits"]) for r in visits), 39)
        self.assertEqual(visits[-1]["hits"], [])

    def test_tagged_checks(self):
        evidence = data("release")
        self.assertEqual(evidence["run"]["commitHash"],
                         data("pair")["observations"]["release"]["revision"])
        tests = evidence["tests"]
        self.assertEqual(len(tests), 8)
        for browser in ("chromium", "firefox"):
            observed = {r["line"]: r for r in tests if r["browser"] == browser}
            self.assertEqual(set(observed), {36, 90, 108, 59})
            for line, end in ((108, 120), (59, 71)):
                self.assertIn([end - 1, 'Expect "toHaveCount"'], observed[line]["steps"])
                self.assertIn([end, 'Expect "toBeHidden"'], observed[line]["steps"])
            self.assertTrue(all(r["retry"] == 0 and r["status"] == "passed"
                                for r in observed.values()))

    def test_path_selection_at_two_scopes(self):
        s = data("selection")
        self.assertEqual(len(s["sample"]), 15)
        self.assertEqual(sum(r["in_pr_commits"] for r in s["sample"]), 12)
        for scope, count, overlap in [("narrow", 66, 6), ("wide", 105, 19)]:
            r = s["results"][scope]
            self.assertEqual((r["pairs"], len(r["overlap"])), (count, overlap))
            self.assertIn([8041, 8042, ["ui-tests/test/tree.spec.ts"]], r["overlap"])
            for arm in data("drafts")["drafts"]:
                self.assertIn(8038, r["replacing_8042"][arm])
                self.assertNotIn(8041, r["replacing_8042"][arm])
        limited = {8041: {"ui-tests/test/tree.spec.ts", "packages/tree-extension/src/index.ts"},
                   8042: {"ui-tests/test/tree.spec.ts"}}
        result = helper("selection").report(limited, data("drafts")["drafts"])
        self.assertEqual(len(result["overlap"]), 1)
        self.assertFalse(any(result["replacing_8042"].values()))
