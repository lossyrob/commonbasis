"""Offline checks of the follow-up, test changes, reports and image identities."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).parent / "width"


def read(name):
    return json.loads((ROOT / name).read_bytes())


def delta(start, end):
    return (datetime.fromisoformat(end.replace("Z", "+00:00")) -
            datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds()


class Width(unittest.TestCase):
    def test_capture(self):
        for name, digest in (
            ("history.json", "2a8c4eb80fe4ffb7121cad893e499de9ce7287e491ff0381e9785990fc9883b1"),
            ("reports.json", "0039894f9755cc741c92756579fcdf5977a180e82055ed63d4ac2c669edc56f4"),
        ):
            self.assertEqual(sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
                             .hexdigest(), digest)

    def test_reference_history(self):
        raw = (ROOT / "references.json").read_bytes()
        self.assertEqual(sha256(raw.replace(b"\r\n", b"\n")).hexdigest(),
                         "9c0bbb568878a346c037063f00b12409a32f66d31521f93ed02e35472d58a5d6")
        refs, h = json.loads(raw), read("history.json")
        self.assertEqual(refs["through"], h["contributor"][0]["parents"][0])
        changes = list(refs["last_change"].values())
        self.assertEqual({k: v for c in changes for k, v in c["blobs"].items()}, h["original"])
        latest = max(changes, key=lambda c: c["when"])
        self.assertEqual(latest["blobs"], refs["settings_refresh"]["files"])
        dates = {k: c["when"][:10] for c in changes for k in c["blobs"]}
        for name, path in (("tree", "mobile"), ("top-hidden", "settings"),
                           ("top-visible", "settings")):
            def day(browser):
                return dates[f"ui-tests/test/{path}.spec.ts-snapshots/{name}-{browser}-linux.png"]
            if name == "tree":
                self.assertEqual((day("firefox"), day("chromium")), ("2026-04-30", "2026-05-21"))
            else:
                self.assertEqual((day("chromium"), day("firefox")), ("2026-05-21", "2026-09-22"))

    def test_separate_actions(self):
        actions = read("history.json")["actions"]
        start = actions["7423"]["mergedAt"]
        follow = actions["7476"]
        self.assertEqual(delta(start, follow["createdAt"]), 180)
        self.assertLess(start, actions["7479"]["earliest_commit"])
        self.assertEqual(delta(start, actions["7479"]["mergedAt"]), 84905)
        self.assertEqual(delta(actions["7479"]["mergedAt"], actions["7424"]["closedAt"]), 1)
        self.assertLess(actions["8036"]["mergedAt"], follow["closedAt"])
        self.assertEqual(delta(actions["8077"]["mergedAt"], follow["closedAt"]), 2)
        self.assertTrue(actions["8036"]["same_author_as_issue"])
        self.assertFalse(actions["8077"]["same_author_as_issue"])

    def test_scope_across_file_edits(self):
        changes = read("history.json")["path_history"]
        expected = [500, 300, 300, 300, 400, None]
        self.assertEqual(len(changes), len(expected))
        for i, entry in enumerate(changes):
            checks = {c["image"]: c for f in entry["files"].values() for c in f["checks"]}
            self.assertEqual(set(checks), {"tree", "top-hidden", "top-visible"})
            self.assertEqual({c["limit"] for c in checks.values()}, {expected[i]})
            self.assertEqual({k for k, c in checks.items() if c["soft"]},
                             {"top-hidden"} if i >= 3 else set())
            self.assertEqual({c["method"] for c in checks.values()},
                             {"toHaveScreenshot" if i >= 4 else "toMatchSnapshot"})

    def test_source_and_report_order(self):
        h = read("history.json")
        reports = read("reports.json")
        remove, update, refreshed, landed = h["contributor"]
        self.assertEqual([r["head"] for r in reports], [
            *remove["parents"], remove["sha"], update["sha"], update["sha"],
            refreshed["sha"], landed["sha"]])
        self.assertEqual(update["parents"], [remove["sha"]])
        self.assertEqual(set(remove["files"]), {"ui-tests/test/mobile.spec.ts",
                                                "ui-tests/test/settings.spec.ts"})
        self.assertEqual(set(update["files"]), {k for k in h["original"]
                                               if h["original"][k] != h["landed"][k]})
        self.assertEqual(reports[2]["tested_tree"], reports[3]["tested_tree"])
        self.assertEqual(delta(reports[1]["archive"]["created_at"], update["date"]), 90)
        fork = h["actions"]["7476"]["referenced_by"][1]
        self.assertLess(fork["at"], reports[1]["archive"]["created_at"])
        self.assertEqual(delta(reports[2]["archive"]["created_at"],
                               h["actions"]["8077"]["createdAt"]), 4305)
        self.assertLess(h["actions"]["8077"]["mergedAt"], reports[-1]["archive"]["created_at"])

    def test_comparisons_and_retries(self):
        h = read("history.json")
        expected = {("firefox", "tree"): 383, ("chromium", "top-hidden"): 379,
                    ("chromium", "top-visible"): 379}
        self.assertEqual(len(h["original"]), 6)
        self.assertEqual(set(h["original"]), set(h["landed"]))
        for i, r in enumerate(read("reports.json")):
            self.assertEqual(r["head_tree"], r["tested_tree"])
            seen = set()
            for case in r["observed"]["cases"]:
                attempts = case["attempts"]
                retry = False
                for attempt in attempts:
                    for image, status in attempt["checks"].items():
                        key = (case["browser"], image)
                        path = f"ui-tests/{case['spec']}-snapshots/{image}-{key[0]}-linux.png"
                        seen.add(path)
                        if i == 1 and key in expected:
                            retry = True
                            self.assertEqual(status, "failed")
                            self.assertEqual(attempt["differences"][image], expected[key])
                            for suffix, table in [("expected", "original"), ("actual", "landed")]:
                                blob = attempt["images"][f"{image}-{suffix}.png"]
                                self.assertEqual(blob, h[table][path])
                            self.assertEqual(attempt["images"][image + "-actual.png"],
                                             h["contributor"][1]["files"][path])
                        else:
                            self.assertEqual(status, "passed")
                        if key not in expected:
                            self.assertEqual(h["original"][path], h["landed"][path])
                self.assertEqual([a["retry"] for a in attempts], [0, 1] if retry else [0])
            self.assertEqual(seen, set(h["original"]))
