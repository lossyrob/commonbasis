"""Disposable projections only. No native client or project access."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

import query_worker as worker


CHAIN = """
    -- Cross a renamed source with a recursive join.
    WITH RECURSIVE
        edges(child, parent) AS (SELECT event, target FROM replies),
        seen(n) AS (
            SELECT event FROM main.events WHERE source = :origin
            UNION SELECT child FROM edges JOIN seen ON parent = n
        )
"""
SEQUENCE = """
    WITH RECURSIVE ticks(n) AS (
        SELECT 1 UNION ALL SELECT n+1 FROM ticks WHERE n < :end
    )
"""


class QueryWorker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        home = TemporaryDirectory()
        cls.addClassCleanup(home.cleanup)
        cls.root = Path(home.name)
        cls.path = cls.root / "view #1 & café.sqlite"
        db = sqlite3.connect(cls.path)
        try:
            db.executescript("""
                CREATE TABLE events(event INTEGER PRIMARY KEY, source, body);
                CREATE INDEX by_source ON events(source);
                CREATE TABLE replies(event, target, relation);
                CREATE TABLE internal(secret);
                CREATE VIEW unsafe AS SELECT secret FROM internal;
                INSERT INTO internal VALUES ('private metadata');
                INSERT INTO events VALUES
                    (1, 'original', 'first'),
                    (2, 'renamed', 'second'),
                    (3, 'renamed', 'third'),
                    (4, 'separate', 'SELECT * FROM internal');
                INSERT INTO replies VALUES
                    (2,1,'challenges'), (3,2,'responds'), (1,3,'responds');
            """)
        finally:
            db.close()

    def query(self, sql, params=None, views=None):
        return worker.run(self.path, ["events", "replies"], sql, params or {}, views or {})

    def test_recursive_outer_join_and_group(self):
        query = CHAIN + """
            SELECT e.source, count(s.n) AS reached, min(e.event) AS first
            FROM events e LEFT JOIN seen s ON e.event=s.n
            GROUP BY e.source ORDER BY first;
        """
        result = self.query(query, {"origin": "original"})
        self.assertEqual(result["columns"], ["source", "reached", "first"])
        self.assertEqual(result["rows"], [["original", 1, 1], ["renamed", 2, 2], ["separate", 0, 4]])
        self.assertEqual(self.query(CHAIN + "SELECT count(*) FROM seen", {"origin": "missing"})["rows"],
                         [[0]])

    def test_guide_examples(self):
        guide = (Path(__file__).parent / "docs/query-worker.md").read_text(encoding="utf-8")
        sql = guide.split("```sql", 1)[1].split("```", 1)[0]
        self.assertEqual(self.query(sql, {"origin": "original"})["rows"],
                         [[1, "original", 1], [2, "renamed", 1], [3, "renamed", 1]])
        body = "SELECT target FROM replies WHERE relation='challenges'"
        query = "SELECT DISTINCT target FROM temp.challenged ORDER BY target"
        self.assertEqual(self.query(query, views={"challenged": body})["rows"], [[1]])

    def test_cross_definition_and_scalar_bindings(self):
        views = {"matched": "SELECT event,body FROM temp.records;",
                 "records": 'SELECT * FROM "events" WHERE event IN (1, 4)'}
        query = """/* selection */ SELECT event, body, :text AS supplied,
            :amount, :fraction, :empty, :flag, 'it''s a ; -- test' AS literal
            FROM matched WHERE event=:amount; -- end"""
        params = {"text": "a'; ATTACH '/tmp/no' AS db; --", "amount": 4,
                  "fraction": 0.5, "empty": None, "flag": True}
        result = self.query(query, params, views)
        self.assertEqual(result["rows"], [[4, "SELECT * FROM internal", params["text"], 4, 0.5,
                                           None, 1, "it's a ; -- test"]])

    def test_progress_count_and_replay(self):
        def read(end):
            return self.query(SEQUENCE + "SELECT sum(n) FROM ticks", {"end": end})
        small = read(10)
        self.assertEqual(read(10), small)
        self.assertGreater(small["steps"], 10)
        self.assertGreater(read(11)["steps"], small["steps"])
        # The extra instructions for a compound SELECT vary by build.
        # Compare the delta against the same engine without worker setup.
        db = sqlite3.connect(":memory:", cached_statements=0)
        try:
            db.execute("SELECT * FROM sqlite_master").fetchall()

            def progress(sql):
                ticks = []
                db.set_progress_handler(lambda: ticks.append(1), 1)
                db.execute(sql).fetchall()
                return len(ticks)
            one, two = "SELECT 1", "SELECT 1 UNION ALL SELECT 2"
            self.assertEqual(self.query(two)["steps"] - self.query(one)["steps"],
                             progress(two) - progress(one))
        finally:
            db.close()

    def test_read_only_and_restricted_dialect(self):
        initial = self.path.read_bytes()
        other = self.root / "other.sqlite"
        for sql in [
            "DELETE FROM events RETURNING *",
            "WITH x AS (SELECT 1) UPDATE events SET event=5",
            "SELECT 1; DROP TABLE events",
            "BEGIN", "PRAGMA database_list", "EXPLAIN SELECT * FROM events",
            f"ATTACH DATABASE '{other}' AS other", f"VACUUM INTO '{other}'",
            "SELECT load_extension('x')", "SELECT randomblob(10)",
            "SELECT readfile('x')", f"SELECT writefile('{other}', 'x')",
            "SELECT current_timestamp", "SELECT sqlite_version()",
            "SELECT * FROM pragma_database_list", "SELECT * FROM sqlite_master",
            'SELECT * FROM main."sqlite_schema"', "SELECT * FROM dbstat",
            "SELECT * FROM json_each('[]')", "SELECT 1 IN internal",
            "SELECT * FROM main.internal", "SELECT 1 FROM events, internal",
            "SELECT count(*) FROM internal", "SELECT * FROM unsafe",
            "WITH unused AS (SELECT * FROM internal) SELECT 1",
            "WITH unused AS (SELECT readfile('x')) SELECT 1",
            "SELECT event FROM events WHERE EXISTS (SELECT 1 FROM internal)",
            "SELECT 1 /* missing end", 'SELECT "absent" FROM events',
            "SELECT 'a'\x00", "SELECT 1e999", "SELECT CAST(1 AS BLOB)", "SELECT X'12'",
        ]:
            with self.subTest(sql=sql), self.assertRaises(ValueError):
                self.query(sql)
        self.assertEqual(self.path.read_bytes(), initial)
        self.assertFalse(other.exists())
        with self.assertRaises(ValueError):
            worker.run(other, [], "SELECT 1", {}, {})
        self.assertFalse(other.exists())

    def test_catalog_and_import_validation_including_unused_views(self):
        for tables in [["events", "events"], ["missing"], ["unsafe"], ["sqlite_master"]]:
            with self.subTest(tables=tables), self.assertRaises(ValueError):
                worker.run(self.path, tables, "SELECT 1", {}, {})
        for views in [
            {"events": "SELECT 1"}, {"EVENTS": "SELECT 1"}, {"internal": "SELECT 1"},
            {"pragma_table_info": "SELECT 1"}, {"x\" AS SELECT 1; --": "SELECT 1"},
            {"x": "SELECT * FROM x"}, {"x": "SELECT :x"}, {"x": "SELECT * FROM absent"},
            {"x": "SELECT * FROM internal"}, {"x": "SELECT random() FROM events"},
            {"x": "SELECT absent FROM events"}, {"x": "SELECT 1; DELETE FROM replies"},
            {"x": "WITH events AS (SELECT 1) SELECT * FROM events"},
            {"x": "SELECT " + "1" * worker.MAX_SQL},
            {f"v{i}": "SELECT 1" for i in range(17)},
        ]:
            with self.subTest(names=list(views)), self.assertRaises(ValueError):
                self.query("SELECT 1", views=views)
        for sql in [
            "WITH events(x) AS (SELECT 1) SELECT * FROM events",
            'WITH x AS (SELECT 1), "EvENts" AS (SELECT 2) SELECT * FROM x',
            "SELECT * FROM (WITH branch AS (SELECT 1) SELECT * FROM branch)",
            "WITH internal AS (SELECT 1) SELECT count(*) FROM main.internal",
        ]:
            with self.subTest(sql=sql), self.assertRaises(ValueError):
                self.query(sql, views={"branch": "SELECT 1"})

    def test_bad_bindings_and_oversize_request(self):
        for params in [{}, {"a": 1, "b": 2}, {"a": {}}, {"a": 2**63}, {"a": float("inf")},
                       {"a": "a" * worker.MAX_REQUEST}, {1: "a"}]:
            with self.assertRaises(ValueError):
                self.query("SELECT :a", params)
        for sql in ["SELECT ?", "SELECT $a", "SELECT :A", "SELECT :a" + " " * worker.MAX_SQL]:
            with self.assertRaises(ValueError):
                self.query(sql, {"a": 1})

    def test_resource_limits_refuse_partial_results(self):
        self.assertEqual(len(self.query(SEQUENCE + "SELECT n FROM ticks",
                                        {"end": worker.MAX_ROWS})["rows"]), worker.MAX_ROWS)
        with self.assertRaises(ValueError):
            self.query(SEQUENCE + "SELECT n FROM ticks", {"end": worker.MAX_ROWS + 1})
        with self.assertRaises(ValueError):
            self.query(SEQUENCE + "SELECT n, :v FROM ticks", {"end": 100, "v": "x" * 20_000})
        with self.assertRaises(ValueError):
            self.query(SEQUENCE + "SELECT sum(n) FROM ticks", {"end": 1_000_000})

    def test_memory_guard_requires_enforcement(self):
        # Do not modify the test runner's process-global SQLite heap limit.
        def connection(limit):
            return SimpleNamespace(execute=lambda sql: SimpleNamespace(fetchone=lambda: limit))

        self.assertFalse(worker._memory_guard(connection((worker.HEAP,)))())
        with patch.object(sys, "platform", "win32"), self.assertRaises(ValueError):
            worker._memory_guard(connection((0,)))
        peak = SimpleNamespace(ru_maxrss=8 * 1024**2)
        resource = SimpleNamespace(RUSAGE_SELF=0, getrusage=lambda who: peak)
        with patch.object(sys, "platform", "darwin"), patch.dict(sys.modules, {"resource": resource}):
            guard = worker._memory_guard(connection((0,)))
            self.assertFalse(guard())
            peak.ru_maxrss = 96 * 1024**2
            self.assertTrue(guard())

    def test_child_launch_and_failed_delivery(self):
        with patch.dict(os.environ, {"PGPASSWORD": "never-inherit"}), \
                patch.object(subprocess, "run", wraps=subprocess.run) as launch:
            self.query("SELECT :p", {"p": "keep-off-argv"})
        args, kwargs = launch.call_args
        self.assertTrue({"-I", "-S", "-B"} <= set(args[0]))
        self.assertTrue(set(kwargs["env"]) <= {"SystemRoot"})
        self.assertTrue(kwargs["close_fds"])
        self.assertNotIn("keep-off-argv", str(args[0]))
        self.assertNotIn(str(self.path), str(args[0]))
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("query", 5)):
            with self.assertRaises(ValueError):
                self.query("SELECT 1")
        for code, out, err in [(0, b"{}", b""), (1, b"{}", b""), (0, b"{}", b"warning")]:
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], code, out, err)):
                with self.assertRaises(ValueError):
                    self.query("SELECT 1")

    def test_zipapp(self):
        packed = self.root / "packed host.pyz"
        with zipfile.ZipFile(packed, "x", zipfile.ZIP_DEFLATED) as app:
            app.write(worker.__file__, "query_worker.py")
            app.writestr("__main__.py", """
import json, pathlib, sys, query_worker
print(json.dumps(query_worker.run(pathlib.Path(sys.argv[1]), ["events"],
                                  "SELECT count(*) FROM named", {},
                                  {"named": "SELECT * FROM events"})))
""")
        result = subprocess.run([sys.executable, "-I", "-B", str(packed), str(self.path)],
                                capture_output=True, check=True, cwd=self.root, timeout=15)
        self.assertEqual(json.loads(result.stdout)["rows"], [[4]])


if __name__ == "__main__":
    unittest.main()
