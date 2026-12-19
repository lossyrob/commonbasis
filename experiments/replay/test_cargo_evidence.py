"""Check the saved Cargo pilot records without running Cargo or archived scripts."""

import csv
import hashlib
import json
from pathlib import Path
import unittest


ARCHIVE = Path(__file__).resolve().parent / "historical" / "cargo"
PUBLIC = "cargo-2022-12-16"
PUBLIC_ARCHIVE_SHA = "5d00209139777d78d79f4adf1265d5b3147f953d61db54ea6720a0a3cf52f1d5"
PUBLIC_BINARY_SHA = "3a1fbbe9c2406652a32baf2014706982d29aaf79b7f42295f73c75f901d2196e"
VARIANTS = ("before", "independent", "alternate", PUBLIC)
CASES = {"features": "host-macro", "artifact": "producer"}


def read_text(name):
    return (ARCHIVE / name).read_text(encoding="utf-8")


def read_rows(name):
    return [json.loads(line) for line in read_text(name).splitlines()]


class CargoEvidenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builds = {row["binary"]: row for row in json.loads(read_text("builds.json"))}
        cls.digests = {name: row["sha256"] for name, row in cls.builds.items()}
        cls.digests[PUBLIC] = PUBLIC_BINARY_SHA
        cls.default_runs = read_rows("execution.jsonl") + read_rows("alternate.jsonl")
        cls.explicit_runs = read_rows("explicit.jsonl")
        cls.witnesses = read_rows("witnesses.jsonl")

    def assert_frozen(self, manifest, allowed_missing):
        names = set()
        for line in read_text(manifest).splitlines():
            digest, name = line.split(maxsplit=1)
            with self.subTest(manifest=manifest, file=name):
                self.assertNotIn(name, names)
                names.add(name)
                path = ARCHIVE / name
                if path.is_file() or name not in allowed_missing:
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
        self.assertTrue(allowed_missing <= names)
        return names

    def test_frozen_materials(self):
        # The thin archive carries the patches' fingerprints but omits their bytes.
        upstream_patches = {"primary.diff", "alternate.diff", "requested.diff"}
        frozen = self.assert_frozen("frozen", upstream_patches)
        prior = self.assert_frozen("prior.frozen", set())
        self.assertTrue({"pilot-plan.md", "roles.tsv", "stage.py", "execution.jsonl",
                         "alternate.jsonl"} <= frozen)
        self.assertTrue({"jobs/Atlas/handoff.md", "jobs/Elbe/handoff.md",
                         "jobs/Atlas/sample/Cargo.toml"} <= prior)

    def test_completed_assignments(self):
        roles = {
            row["id"]: (row["variant"], row["role"])
            for row in csv.DictReader(read_text("roles.tsv").splitlines(), delimiter="\t")
        }
        self.assertEqual({p.parent.name for p in ARCHIVE.glob("jobs/*/calls.txt")},
                         {"Atlas", "Elbe", "Rose", "Teal"})
        self.assertEqual(roles["Atlas"], ("before", "smoke"))
        self.assertEqual(roles["Elbe"], ("before", "onboard"))
        self.assertEqual(roles["Rose"], ("independent", "source"))
        self.assertEqual(roles["Teal"], ("alternate", "source"))
        self.assertCountEqual(
            [roles[name] for name in roles.keys() - {"Atlas", "Elbe", "Rose", "Teal"}],
            [(variant, role) for variant in ("independent", "alternate")
             for role in ("cue", "prior")],
        )
        for name in ("Rose", "Teal"):
            with self.subTest(reviewer=name):
                calls = [line.split(maxsplit=4) for line in read_text(f"jobs/{name}/calls.txt").splitlines()]
                self.assertEqual({call[3] for call in calls}, {"base", "proposal"})
                self.assertTrue((ARCHIVE / "jobs" / name / "review.md").is_file())

    def test_build_provenance_and_warm_exclusion(self):
        logs = json.loads(read_text("compile-lines.json"))
        sources = {"before": "before", "independent": "changed", "alternate": "alternate"}
        for name, source in sources.items():
            with self.subTest(binary=name):
                build = self.builds[name]
                self.assertEqual(build["source"], source)
                self.assertTrue(any(line.startswith("Compiling cargo ")
                                    and line.endswith(f"(ROOT/{source})")
                                    for line in logs[build["log"]]))
                self.assertRegex(build["sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(len({self.builds[name]["target"] for name in sources}), 3)
        self.assertEqual(len({self.digests[name] for name in VARIANTS}), 4)

        warm = self.builds["changed"]
        before = self.builds["before"]
        self.assertEqual(warm["source"], sources["independent"])
        for key in ("sha256", "bytes", "target"):
            self.assertEqual(warm[key], before[key])
        self.assertTrue(logs[warm["log"]])
        self.assertFalse(any(line.startswith("Compiling ") for line in logs[warm["log"]]))
        rows = read_rows("warm.jsonl")
        self.assertCountEqual([(row["case"], row["enabled"]) for row in rows],
                              [(case, enabled) for case in CASES for enabled in (False, True)])
        for row in rows:
            self.assertEqual(row["name"], "changed")
            self.assertEqual(row["sha256"], before["sha256"])

        december = [line.split()[2] for line in read_text("checksums.txt").splitlines()
                    if line.startswith("2022-12-16 ")]
        self.assertEqual(december, [PUBLIC_ARCHIVE_SHA])
        self.assertNotEqual(PUBLIC_ARCHIVE_SHA, PUBLIC_BINARY_SHA)

    def assert_run_matrix(self, rows, enabled_modes, explicit):
        self.assertCountEqual(
            [(row["name"], row["case"], row["enabled"]) for row in rows],
            [(variant, case, enabled) for variant in VARIANTS
             for case in CASES for enabled in enabled_modes],
        )
        missing = {
            ("before", "artifact"): "CARGO_BIN_FILE_PRODUCER",
            ("independent", "features"): "cannot find module or crate `host_macro`",
        }
        for row in rows:
            variant, case, enabled = row["name"], row["case"], row["enabled"]
            with self.subTest(variant=variant, case=case, enabled=enabled, explicit=explicit):
                self.assertIs(row.get("explicit", False), explicit)
                self.assertIsInstance(enabled, bool)
                self.assertEqual(row["sha256"], self.digests[variant])
                diagnostic = missing.get((variant, case)) if enabled else None
                selected = enabled and diagnostic is None
                unit = CASES[case]
                consumer = {"features": "ordinary-consumer", "artifact": "artifact-consumer"}[case]
                self.assertIn(consumer, row["units"])
                self.assertEqual(unit in row["units"], selected)
                if case == "features":
                    self.assertIs(row["tree_macro"], selected)
                receipt = row["receipt"]
                self.assertEqual(row["status"], 101 if diagnostic else 0)
                self.assertEqual(any(line.startswith(f"Compiling {unit} ") for line in receipt),
                                 selected)
                if diagnostic:
                    self.assertTrue(any(line.startswith("error") and diagnostic in line
                                        for line in receipt), receipt)
                else:
                    self.assertTrue(any(line.startswith("Finished ") for line in receipt), receipt)

    def test_default_and_explicit_activation(self):
        self.assert_run_matrix(self.default_runs, (False, True), explicit=False)
        self.assert_run_matrix(self.explicit_runs, (True,), explicit=True)

    def test_driver_review_witnesses(self):
        for variant in VARIANTS:
            rows = [row for row in self.witnesses if row["name"] == variant]
            with self.subTest(variant=variant):
                for row in rows:
                    self.assertEqual(row["sha256"], self.digests[variant])

                nested, = [row for row in rows if row["case"] == "nested"]
                self.assertEqual((nested["command"], nested["flags"], nested["status"]),
                                 ("build", ["-Z", "bindeps"], 101))
                errors = "\n".join(nested["errors"])
                if variant in ("alternate", PUBLIC):
                    for token in ("panicked", "features did not find", 'name: "helper"', "NormalOrDev"):
                        self.assertIn(token, errors)
                else:
                    self.assertIn("CARGO_BIN_FILE_HELPER` not defined at compile time", errors)
                    self.assertNotIn("panicked", errors)

                macro = [row for row in rows if row["case"] == "optional-macro"]
                self.assertCountEqual([(row["command"], row["flags"], row["status"]) for row in macro],
                                      [("build", [], 0), ("build", ["-F", "macro-impl"],
                                                         101 if variant == "independent" else 0)])
                if variant == "independent":
                    enabled, = [row for row in macro if row["flags"]]
                    self.assertIn("cannot find module or crate `macro_impl`", "\n".join(enabled["errors"]))

                edge = {row["command"]: row for row in rows if row["case"] == "host-edge"}
                self.assertEqual(edge["build"]["flags"], ["-Z", "unstable-options", "--unit-graph"])
                self.assertEqual(edge["build"]["status"], 0)
                self.assertEqual(edge["run"]["status"], 0)
                bad_edge = variant == "independent"
                self.assertCountEqual(edge["build"]["bridge"], [
                    {"features": [], "deps": ["leaf"] if bad_edge else []},
                    {"features": ["default", "leaf"], "deps": ["leaf"]},
                ])
                self.assertCountEqual(edge["run"]["flags"], [
                    {"feature": False, "leaf": bad_edge}, {"feature": True, "leaf": True},
                ])

                targeted = [row for row in rows if row["case"] == "targeted"]
                flags = ["-Z", "bindeps"]
                on_flags = flags + ["-F", "tool"]
                self.assertCountEqual([(row["command"], row["flags"], row["status"]) for row in targeted],
                                      [("run", flags, 0), ("run", on_flags, 101 if variant == "before" else 0),
                                       ("tree", on_flags, 0 if variant == "independent" else 101)])
                tree, = [row for row in targeted if row["command"] == "tree"]
                if variant == "independent":
                    self.assertTrue(any("targeted v" in line for line in tree["lines"]))
                    self.assertFalse(any("tool v" in line for line in tree["lines"]))
                else:
                    for token in ("panicked", 'name: "tool"', "NormalOrDev"):
                        self.assertIn(token, "\n".join(tree["errors"]))

                smoke = [row for row in rows if row["case"] == "smoke"]
                self.assertEqual([(row["command"], row["status"], row.get("lines")) for row in smoke], [
                    ("run", 0, ["words=2", "test-fixtures=false"]), ("test", 0, None),
                    ("run", 0, ["words=2", "test-fixtures=false"]),
                    ("run", 0, ["words=2", "test-fixtures=true"]),
                ])
        self.assertEqual(len(self.witnesses), 48)


if __name__ == "__main__":
    unittest.main()
