"""Exercise the standalone reader with hand-checked, offline returns."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import compare


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "tools/investigation"
MODEL, OLD, NEW = [DATA / (name + ".json") for name in ("launcher", "p12", "p13")]
L8 = "52475526738/1/162337371624/8/verify"
L10 = "52475526738/1/162337371624/10/verify"
W8 = "52475526738/1/162337371605/8/verify"
NEXT8 = "52483285344/1/162363137091/8/verify"
NEXT10 = "52483285344/1/162363137091/10/verify"


class ReturnTests(unittest.TestCase):
    def setUp(self):
        self.model, self.old, self.new = [compare.load(path)[0] for path in (MODEL, OLD, NEW)]

    def run_case(self, use="linux", **kw):
        return compare.compare(self.model, self.old, self.new, use, **kw)

    def test_complete_then_retarget(self):
        result = self.run_case()
        cells = result["readings"]
        self.assertCountEqual(cells["broad"]["before"]["support"], [L8, L10])
        self.assertCountEqual(cells["broad"]["after"]["support"], [L8, L10, NEXT8, NEXT10])
        self.assertEqual(cells["installed"]["before"]["imports"], ["any-v1", "installed-v2"])
        self.assertEqual(cells["installed"]["before"]["support"], [L8])
        self.assertEqual(result["changes"]["evidence/installed"]["gained"], [NEXT8])
        self.assertCountEqual(result["changes"]["meaning/after"]["lost"], [L10, NEXT10])
        move = self.run_case(target="8b16f39", retarget="98b62d9")
        self.assertEqual(move["changes"]["evidence/broad"]["changed"], [])
        self.assertEqual(move["changes"]["target/installed"]["lost"], [L8])
        self.assertEqual(move["changes"]["target/installed"]["gained"], [NEXT8])
        self.assertTrue(all(c["answer"] == "entailed" for c in move["readings"]["installed"].values()))
        self.assertEqual(self.run_case(target="other")["readings"]["broad"]["after"]["answer"], "open")

    def test_same_definition_other_use(self):
        win = self.run_case("windows")["readings"]
        self.assertEqual(win["installed"]["before"]["support"], [W8])
        self.assertEqual(win["installed"]["before"]["imports"], ["any-v1", "installed-v2"])
        self.assertEqual(win["broad"]["before"]["support"], [W8])
        self.assertEqual(self.run_case("hypothesis")["readings"]["broad"]["before"]["answer"], "open")

    def test_no_job_level_join(self):
        tls = self.run_case("linux-tls")["readings"]
        self.assertEqual(tls["broad"]["before"]["support"], [L10])
        self.assertEqual(tls["installed"]["before"]["answer"], "ruled_out")
        self.assertEqual(tls["installed"]["after"]["answer"], "ruled_out")
        # Can't exclude a combined execution when we don't know the launch path.
        row = self.new["records"][L10]
        row["claims"]["8b16f39-pg"].remove("!installed")
        row["unknown"] = {"installed": "withheld"}
        result = self.run_case("linux-tls")["readings"]
        self.assertEqual(result["installed"]["after"]["answer"], "open")
        self.assertTrue(result["installed"]["after"]["review"])
        examples = result["installed"]["after"]["rows"][L10]["examples"]
        self.assertTrue(examples["yes"]["installed"])
        self.assertFalse(examples["no"]["installed"])
        self.assertEqual(result["broad"]["after"], tls["broad"]["after"])

    def test_objection_reopens_only_affected_reading(self):
        self.new = deepcopy(self.old)
        self.new["records"][L8]["objections"] = {"installed": "wrapper changed"}
        result = self.run_case()
        self.assertEqual(result["changes"]["evidence/installed"]["retained"], [L8])
        self.assertEqual(result["changes"]["evidence/installed"]["changed"], [L8])
        self.assertFalse(result["readings"]["broad"]["after"]["review"])
        self.assertEqual(result["readings"]["installed"]["after"]["disputed"], [L8])
        self.assertTrue(result["readings"]["installed"]["after"]["review"])

    def test_multiple_sources_are_unordered(self):
        for case in (self.old, self.new):
            case["sources"]["also"] = "independent reading"
            case["records"][L8]["claims"]["also"] = ["installed"]
        claims = self.new["records"][L8]["claims"]
        self.new["records"][L8]["claims"] = dict(reversed(list(claims.items())))
        result = self.run_case(target="8b16f39")
        self.assertEqual(result["changes"]["evidence/installed"]["changed"], [])
        row = result["readings"]["installed"]["after"]["rows"][L8]
        self.assertEqual(row["premises"]["installed"], ["8b16f39-local", "also"])

    def test_incompatible_bindings(self):
        self.new["sources"]["trace"] = "controlled counterexample"
        self.new["records"][L10]["claims"]["trace"] = ["installed"]
        result = self.run_case("linux-tls")["readings"]
        self.assertEqual(result["broad"]["after"]["answer"], "entailed")
        self.assertEqual(result["installed"]["after"]["answer"], "conflict")
        self.assertEqual(result["installed"]["after"]["rows"][L10]["conflicts"], ["installed"])

    def test_missing_and_withheld_inventory(self):
        del self.new["records"][L10]
        result = self.run_case("linux-tls")["readings"]["installed"]["after"]
        self.assertEqual(result["answer"], "open")
        self.assertEqual(result["gaps"], {L10: "missing"})
        self.new["gaps"] = {L10: "access withheld"}
        after = self.run_case()["readings"]["installed"]["after"]
        self.assertEqual(after["gaps"][L10], "access withheld")
        self.assertTrue(after["review"])
        self.assertEqual(after["answer"], "entailed")  # Other positive evidence remains.
        self.new["gaps"][W8] = "also present"
        with self.assertRaisesRegex(ValueError, "multiply"):
            self.run_case()

    def test_unmapped_and_recursive_definitions(self):
        self.model["definitions"]["any-v1"]["test"] = "similarly-spelled"
        with self.assertRaisesRegex(ValueError, "unmapped"):
            self.run_case()
        self.model["definitions"]["any-v1"]["test"] = "@installed-v2"
        with self.assertRaisesRegex(ValueError, "circular"):
            self.run_case()

    def test_version_and_identity_guards(self):
        self.new["inventory"][L8] = "different"
        with self.assertRaisesRegex(ValueError, "changed target"):
            self.run_case()
        self.new["inventory"][L8] = "8b16f39"
        self.new["sources"]["8b16f39-local"] = "silently changed"
        with self.assertRaisesRegex(ValueError, "changed source"):
            self.run_case()
        with self.assertRaisesRegex(ValueError, "reverse"):
            compare.compare(self.model, self.new, self.old, "linux")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            json.loads('{"occurrence": {}, "occurrence": {}}', object_pairs_hook=compare.unique)

    def test_correlated_unknown_and_budget(self):
        self.model["definitions"]["any-v1"]["test"] = {"any": ["would_pass", {"not": "would_pass"}]}
        self.assertEqual(self.run_case()["readings"]["broad"]["before"]["answer"], "entailed")
        with self.assertRaises(OverflowError):
            self.run_case(limit=1)

    def test_unrelated_capture_case(self):
        files = ["capture", "through-228", "through-234"]
        inputs = [compare.load(DATA / (f + ".json"))[0] for f in files]

        def counts(use):
            result = compare.compare(*inputs, use)
            return [[len(cell["support"]) for cell in pair.values()]
                    for pair in result["readings"].values()]

        self.assertEqual(counts("count"), [[8, 9], [1, 2]])
        self.assertEqual(counts("recorded"), [[1, 1], [1, 1]])
        self.assertEqual(counts("mismatch"), [[0, 0], [0, 0]])
        self.assertEqual(counts("missing"), [[7, 8], [0, 1]])
        cells = compare.compare(*inputs, "missing")["readings"]["enabled"]
        self.assertEqual(cells["before"]["answer"], "ruled_out")
        self.assertEqual(cells["after"]["support"], ["a/233/lookup"])

    def test_unknown_scope_and_typos(self):
        self.new["records"][L10]["claims"]["typo"] = ["passed"]
        with self.assertRaisesRegex(ValueError, "missing source"):
            self.run_case()
        del self.new["records"][L10]["claims"]["typo"]
        self.new["records"][L10]["objection"] = "wrong plural"
        with self.assertRaisesRegex(ValueError, "expected fields"):
            self.run_case()
        del self.new["records"][L10]["objection"]
        del self.new["inventory"][L10]
        with self.assertRaisesRegex(ValueError, "unexpected"):
            self.run_case()

    def test_silent_import_substitution(self):
        # Resolution follows the referenced ID, never a matching prefix or name.
        rule = self.model["definitions"].pop("installed-v2")
        self.model["definitions"]["installed-v20"] = rule
        with self.assertRaisesRegex(ValueError, "unmapped meaning"):
            self.run_case()

    def test_conditional_answer_does_not_clear_a_challenge(self):
        result = subprocess.run([sys.executable, "-B", ROOT / "compare.py", MODEL, OLD, OLD,
                                 "--use", "linux", "--challenge", L8, "installed", "wrapper?", "--json"],
                                capture_output=True, check=True)
        case = json.loads(result.stdout)
        self.assertEqual(case["sha256"]["before"], case["sha256"]["after"])
        self.assertEqual(case["challenge"], [L8, "installed", "wrapper?"])
        self.assertEqual(case["changes"]["evidence/installed"]["retained"], [L8])
        self.assertTrue(case["readings"]["installed"]["after"]["review"])
        self.assertFalse(case["readings"]["installed"]["before"]["review"])
        self.assertFalse(case["readings"]["broad"]["after"]["review"])

    def test_cli_rejects_silent_replacement(self):
        command = [sys.executable, "-B", ROOT / "compare.py", MODEL, NEW, NEW,
                   "--use", "linux", "--target", "98b62d9", "--retarget", "8b16f39",
                   "--challenge", NEXT8, "installed", "Check B8", "--json"]
        for extra in (["--challenge", L8, "installed", "Check A8"],
                      ["--use", "windows"], ["--target=8b16f39"], ["--retarget", "98b62d9"]):
            with self.subTest(extra=extra):
                result = subprocess.run(command + extra, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"only once", result.stderr)

    def test_challenge_must_reach_a_later_reading(self):
        command = [sys.executable, "-B", ROOT / "compare.py", MODEL, NEW, NEW,
                   "--use", "linux", "--target", "98b62d9", "--json", "--challenge"]
        for key, atom in [(L8, "installed"), (NEXT8, "tls")]:
            with self.subTest(key=key, atom=atom):
                result = subprocess.run(command + [key, atom, "Check"], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"reaches no reading", result.stderr)
        result = subprocess.run(command + [L8, "installed", "Check A8", "--retarget", "8b16f39"],
                                check=True, capture_output=True)
        readings = json.loads(result.stdout)["readings"]
        self.assertEqual(readings["installed"]["retarget"]["disputed"], [L8])
        self.assertFalse(readings["installed"]["after"]["review"])
        self.assertFalse(readings["broad"]["retarget"]["review"])

    def test_cli_no_partial_answer(self):
        def call(model):
            return subprocess.run([sys.executable, "-B", ROOT / "compare.py", model, OLD, NEW,
                                   "--use", "linux", "--json"], capture_output=True)
        ordinary = call(MODEL)
        self.assertEqual(ordinary.returncode, 0, ordinary.stderr)
        self.assertIn("reader", json.loads(ordinary.stdout)["sha256"])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "model.json"
            atoms = {"x" + str(i): "unknown" for i in range(15)}
            self.model["atoms"].update(atoms)
            self.model["uses"]["linux"]["test"] = {"all": list(atoms)}
            path.write_text(json.dumps(self.model), encoding="utf-8")
            stopped = call(path)
            self.assertNotEqual(stopped.returncode, 0)
            self.assertEqual(stopped.stdout, b"")
            self.assertIn(b"unfinished", stopped.stderr)
