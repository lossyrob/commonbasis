"""Local history with a changed API, an unchanged caller and a lost exception."""
import ast
from contextlib import redirect_stdout
import io
from pathlib import Path
import subprocess
import tempfile
import unittest

import intake
import keywords


class Return(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "-q")
        (self.repo / "pkg").mkdir()

    def git(self, *args):
        return subprocess.check_output([
            "git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.org",
            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
            env=intake.git_env()).decode().strip()

    def commit(self, api, tests):
        (self.repo / "pkg" / "api.py").write_text(api, encoding="utf-8")
        (self.repo / "test_app.py").write_text(tests, encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "change")
        return self.git("rev-parse", "HEAD")

    def test_revisit_after_migration_and_recovery(self):
        tests = """raise AssertionError('must never execute')
@pytest.mark.parametrize('value', [
    'one',
    None,
    'two',
])
def test_use(value):
    api.Client(old=value)
    other(old=value)
    api.Client(**options)
"""
        old = self.commit("class Client:\n    def __init__(self, *, old): pass", tests)
        api = "class Client:\n    def __init__(self, *, new): pass"
        migrated = tests.replace("Client(old=", "Client(new=")
        new = self.commit(api, migrated.replace("    None,\n", ""))
        recovered = self.commit(api, migrated.replace("'one'", '"one"'))
        # Read the earlier states with a dirty, non-parsing working file.
        (self.repo / "test_app.py").write_text("]", encoding="utf-8")
        report = keywords.scan(self.repo / "pkg", "pkg", old, new, recheck=new)
        self.assertEqual([s["matches"] for s in report["sites"]], [[0], []])
        self.assertEqual(report["calls_with_unpacking"], 1)
        self.assertEqual(report["changes"][0]["name"], "Client.__init__")
        self.assertEqual(len(report["later_sites"]), 1)
        self.assertEqual(report["later_sites"][0]["matches"], [])
        self.assertEqual(report["tests"][0]["old_rows_without_match"], [4])
        out = io.StringIO()
        with redirect_stdout(out):
            keywords.summary(report)
        self.assertIn("unmatched old rows [4]", out.getvalue())
        reread = keywords.scan(self.repo, "pkg", old, new, self.repo, old, recovered)
        self.assertEqual(reread["tests"][0]["old_rows_without_match"], [])
        self.assertEqual(reread["coverage"]["recheck"]["commit"], recovered)
        self.assertEqual(report["tests"][0]["old_rows_without_match"], [4])

    def test_bad_or_missing_input_cannot_mean_quiet(self):
        old = self.commit("def run(key): pass", "run(key=1)")
        bad = self.commit("def run(): pass", "invalid !")
        for revision in ("HEAD", "", "0" * 40, self.git("rev-parse", "HEAD:test_app.py")):
            with self.assertRaises((ValueError, subprocess.CalledProcessError)):
                keywords.scan(self.repo, "pkg", old, revision)
        with self.assertRaises(ValueError):
            keywords.scan(self.repo, "missing", old, bad)
        with self.assertRaises(ValueError):
            keywords.scan(self.repo, "pkg", old, bad, callers=self.repo)
        self.assertNotIn("tests", keywords.scan(self.repo, "pkg", old, bad))
        with self.assertRaises(SyntaxError):
            keywords.scan(self.repo, "pkg", old, bad, recheck=bad)

    def test_ambiguous_methods_unpacking_and_moves(self):
        before = {"api": ast.parse("""
class A:
    async def send(self, count): pass
class B:
    def send(self, *, count): pass
def gone(old): pass
def overloaded(old): pass
def overloaded(new): pass
""")}
        after = {"api": ast.parse("""
class A:
    async def send(self, count, /): pass
class B:
    def send(self, **options): pass
def overloaded(new): pass
""")}
        changes, missing = keywords.changes(before, after)
        self.assertEqual(missing, 2)
        self.assertEqual([c["catch_all"] for c in changes], [False, True])
        caller = {"a": ast.parse("def test_send(): obj.send(count=1, **kwargs)")}
        sites, unpacked = keywords.find(changes, caller)
        self.assertEqual(unpacked, 1)
        self.assertEqual(sites[0]["matches"], [0, 1])
        moved = list(keywords.revisit(caller, {"b": caller["a"]}, sites))
        self.assertEqual(moved[0]["after"], [])
        self.assertIn("no longer", moved[0]["review"])

    def test_tables_are_multisets_and_dynamic_cases_stay_open(self):
        def tree(rows):
            return {"a": ast.parse("@pytest.mark.parametrize('x', " + rows +
                                   ")\ndef test_run(x): run(key=x)")}
        old = tree("[1, 2, 2]")
        sites, _ = keywords.find([{"keyword": "key", "target": "run"}], old)
        def compare(rows):
            return list(keywords.revisit(old, tree(rows), sites))[0]
        self.assertEqual(compare("[2, 1, 2]")["old_rows_without_match"], [])
        self.assertEqual(compare("[2, 1]")["old_rows_without_match"], [1])
        self.assertIn("review", compare("cases()"))


if __name__ == "__main__":
    unittest.main()
