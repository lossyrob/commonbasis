"""Coverage failures are different from completed searches with no matches."""

from argparse import Namespace
from pathlib import Path
import json
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import investigate as sql


class InvestigationTests(unittest.TestCase):
    def test_missing_page(self):
        args = Namespace(at="at:p:0:1", project="p", page_size=2)
        page = dict(pin=args.at, through=1, revision=0, after=0, project="p", after_revision=0,
                    read_through=0, events=[], next_cursor=None)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            sql.collect(lambda *_: page, args)
        page.update(read_through=1, events=[dict(event=1, receipt="r", kind="receipt", project="p")])
        with self.assertRaisesRegex(ValueError, "incomplete reports"):
            sql.collect(lambda *_: dict(page, reports=[]), args)

    def test_both_selectors_must_answer(self):
        args = Namespace(at="at:p:0:2", project="p")
        receipts, entries = {}, []
        for n in (1, 2):
            action = dict(kind="proposal", checks=[dict(id="verify")])
            entry = dict(action=action)
            finding = dict(note="commonbasis:workstream:v1\n" + json.dumps(entry),
                           source="f", source_revision="v", basis="pin")
            receipts[str(n)] = dict(event=n, finding=finding, actor="a")
            entries.append(dict(event=n, stream=1, source="f", revision="v", basis="pin",
                                receipt=str(n), actor="a", entry=entry))

        def answer(command, option, selector, *_):
            n = int(selector)
            return dict(pin=args.at, selector=dict(event=n), invalid=[], entries=entries,
                        matched=[n], checks={k: dict(verify={}) for k in receipts})

        expected, rows, _, _, routes = sql.work(answer, args, receipts)
        self.assertEqual((expected, sorted(rows), len(routes)), ([1, 2], [1, 2], 4))

        def incomplete(*params):
            response = answer(*params)
            if params[2] == "2":
                response.update(entries=entries[1:], checks={"2": dict(verify={})})
            return response

        with self.assertRaisesRegex(ValueError, "incomplete workstream"):
            sql.work(incomplete, args, receipts)
        with self.assertRaisesRegex(ValueError, "wrong workstream"):
            sql.work(lambda *_: answer("workstream", "--event", "1"), args, receipts)

        entries[1]["stream"] = 2
        entries[1]["entry"]["action"]["checks"][0]["uses"] = [dict(proposal=1, relies=False)]
        sql.work(answer, args, receipts)
        with self.assertRaisesRegex(ValueError, "incomplete connected"):
            sql.work(incomplete, args, receipts)

    def test_external_inventory_and_arrival(self):
        row = dict(id="a", locator="file", revision="1", body="earlier result",
                   effective="2025-01-01", available="2025-03-01T00:00:00Z")
        data = dict(through="2025-02-01T00:00:00Z", expected={"a": ["file", "1"]}, sources=[])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sources.json"

            def read():
                path.write_text(json.dumps(data), encoding="utf-8")
                return sql.external(path)

            with self.assertRaisesRegex(ValueError, "inventory"):
                read()
            data["sources"].append(row)
            with self.assertRaisesRegex(ValueError, "after cutoff"):
                read()
            data.update(through=row["available"])
            self.assertEqual(read()[0], [row])
            row["revision"] = "2"
            with self.assertRaisesRegex(ValueError, "unexpected"):
                read()

    def test_traversal_limits_and_missing_import(self):
        def run(statement, imports=None):
            db = sqlite3.connect(":memory:")
            try:
                return sql.query(db, imports or {}, statement, {})
            finally:
                db.close()

        recursive = "WITH RECURSIVE s(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM s WHERE n<4) "
        self.assertEqual(run(recursive + "SELECT sum(n) FROM s")["rows"], [(10,)])
        self.assertEqual(run("SELECT 1 WHERE 0")["rows"], [])
        with self.assertRaises(sqlite3.Error):
            run("SELECT 1", {"ignored": "SELECT * FROM missing"})
        for statement in ["ATTACH ':memory:' AS other", "SELECT * FROM sqlite_master", "PRAGMA database_list"]:
            with self.assertRaises(sqlite3.Error):
                run(statement)
        with self.assertRaisesRegex(ValueError, "incomplete result"):
            run(recursive.replace("n<4", "n<2020") + "SELECT n FROM s")


if __name__ == "__main__":
    unittest.main()
