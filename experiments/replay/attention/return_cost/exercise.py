"""Contract checks on disposable local fixtures and intentionally damaged replies."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .reader import base, recover
from .measure import Session


class Bounded(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cli = Session(temp.name, None, BINARY)

    @patch.object(base, "_PAGE_SIZE", "1")
    def test_pages_reversal_concurrent_writer_and_interval_cache(self):
        c = self.cli
        before = c.view()
        receipt = c("note", "run")["receipt"]
        c.publish(c.change("proof", receipt=receipt),
                  c.change("plan", "work", [("proof", 1)]))
        c("note", "recheck", "--corrects", receipt)
        c.publish(c.change("proof", text="pause"))
        c.publish(c.change("proof"))
        c("note", "pending")
        expected = base.recover(c, before)

        def append(*args):
            page = c(*args)
            if args[0] == "view":
                c.publish(c.change("later"))
            return page

        start = len(c.calls)
        actual = recover(append, before)
        self.assertEqual(expected, actual)
        self.assertEqual(sum(cmd == "history" for cmd, _ in c.calls[start:]), 4)
        prior = c("view", "--limit", "1", "--at", actual["pin"])
        self.assertEqual([e["kind"] for e in recover(c, prior)["events"]], ["arrival", "publication"])

    def test_quiet_two_consumers_and_replaced_route(self):
        c = self.cli
        receipt = c("note", "reader")["receipt"]
        c.publish(c.change("reader", receipt=receipt),
                  c.change("contract", targets=[("reader", 1)]),
                  c.change("plan", "work", [("contract", 2)]),
                  c.change("approval", "decision", [("contract", 2)]))
        c.publish(c.change("contract"),
                  c.change("peer", "work", [("contract", 5)]))
        c("note", "old toolchain", "--corrects", receipt)
        prior = c.view()
        expected = base.recover(c, prior, 1)
        start = len(c.calls)
        actual = recover(c, prior, 1)
        self.assertEqual(actual, expected)
        self.assertEqual(sum(cmd == "history" for cmd, _ in c.calls[start:]), 1)
        routes = actual["focus"]["inspect"][0]["paths"]
        self.assertEqual({p[-1]["from"] for p in routes}, {"plan", "approval"})

    def test_bad_citations_even_with_zero_budget(self):
        c = self.cli
        c.publish(c.change("plan"), c.change("proof", targets=[("plan", 1)]))
        c.publish(c.change("plan", "work", [("proof", 2)]))
        prior = c.view()
        self.assertEqual(recover(c, prior), base.recover(c, prior))
        for fault in ("missing", "wrong-id", "future", "wrong-pin", "wrong-revision"):
            def break_read(*args):
                page = c(*args)
                if args[0] == "history":
                    row = page["revisions"][0]
                    if fault == "missing":
                        page["revisions"].clear()
                    elif fault == "wrong-id":
                        row["change"]["claim"]["id"] = "other"
                    elif fault == "future":
                        row["change"]["claim"]["links"] = [
                            {"kind": "depends_on", "target": "proof", "revision": 2}]
                    elif fault == "wrong-pin":
                        page["pin"] = "foreign"
                    else:
                        row["revision"] += 1
                return page
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                recover(break_read, prior, 0)

    @patch.object(base, "_PAGE_SIZE", "1")
    def test_missing_or_shifted_page(self):
        c = self.cli
        before = c.view()
        c.publish(c.change("a"), c.change("b"))
        for command, key, value in [("history", "next_cursor", None), ("history", "after_revision", 0),
                                    ("inbox", "after", 0), ("inbox", "receipts", [])]:
            def tamper(*args):
                page = c(*args)
                if args[0] == command and (key == "next_cursor" or "--cursor" in args):
                    page[key] = value
                return page
            with self.subTest(key=key), self.assertRaises(ValueError):
                recover(tamper, before)


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main()
