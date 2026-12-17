"""Offline checks for the paired historical readings."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from coverage_cases import audit, probes, study
from kafka.source_reader import run


class CoverageCasesTest(unittest.TestCase):
    def test_names_exclude_queries_lines_and_repeats(self):
        trace = [{"args": ["find", "*", "change"]},
                 {"args": ["read", "b.py:2-6", "src/a.py:1-3"]},
                 {"args": ["read", "b.py:14-22"]}]
        self.assertEqual(study.requested(trace), ["b.py", "src/a.py"])
        with self.assertRaises(ValueError):
            study.view("writer", {}, "names", note="unexpected", names=["b.py"])

    def test_arrival_excludes_the_note_and_partial_reads(self):
        path = study.CASES["dtype"]["path"]
        body = "\n" * 397 + "first\nnext\n"
        data = study.view("dtype", {path: body}, "note", "first and next")
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "reader"
            digest = study.prepare(root, data)
            for q in [["start"], ["find", "*", "first"], ["read", path + ":398-399"],
                      ["find", "*", "next"]]:
                run(root, q)
            log = list(map(json.loads, (root / "trace.jsonl").read_bytes().splitlines()))
        item = dict(case="dtype", view_sha256=digest, trace=log[:2])
        self.assertIsNone(audit.arrival(data, item))
        item["trace"] = log
        self.assertEqual(audit.arrival(data, item), (3, sum(q["bytes"] for q in log[:3])))
        log[-1]["sha256"] = sha256(b"").hexdigest()
        with self.assertRaises(ValueError):
            audit.arrival(data, item)

    def test_changed_source_withdraws_interpretation(self):
        with self.assertRaisesRegex(ValueError, "Unreviewed source"):
            probes.probe("alias", "before", "pass")

    def test_range_reuse_checks_the_actual_destination(self):
        path = study.CASES["dtype"]["path"]
        source = {path: "\n" * 397 + "first\nsecond\n"}
        author = dict(trace=[dict(args=["read", path + ":398-399"])])
        self.assertEqual(audit.first_read(source, "dtype", "after", author)[0], 2)
        self.assertIsNone(audit.first_read(source, "dtype", "after", author, 100))

    def test_writer(self):
        old = """def test_terminal_reporter_writer_attr():
    original_tw = terminal_reporter._tw
    other = copy.copy(original_tw)
    terminal_reporter.writer = original_tw
"""
        new = old.replace("writer = original_tw", "writer = other")
        self.pair("writer", old, new)

    def test_dtype(self):
        old = """def test_dtype_error():
    for dtype in [np.bool_, np.int_]:
        check(dtype=np.int)
"""
        self.pair("dtype", old, old.replace("=np.int)", "=dtype)"))

    def test_sequence(self):
        self.pair("sequence", "for bad in ['long'], ['abc', 'x']:",
                  "for bad in [('long',)], [(1, 2, 3)]:")

    def test_alias(self):
        old = """from multiprocessing.queues import SimpleQueue
from queue import SimpleQueue
def test_subscriptable():
    types = [SimpleQueue, SimpleQueue]
"""
        new = old.replace("SimpleQueue\nfrom", "SimpleQueue as MP\nfrom").replace(", SimpleQueue]", ", MP]")
        self.pair("alias", old, new)

    def pair(self, key, old, new):
        interpret = getattr(probes, key)
        self.assertEqual(probes.detects(key, interpret(old)), (False, True))
        self.assertEqual(probes.detects(key, interpret(new)), (True, True))

    def test_assessment(self):
        self.assertTrue(audit.primary("11000"))
        for code in ("11101", "11110", "01100", "10100"):
            self.assertFalse(audit.primary(code))
        saved = audit.readings()
        self.assertEqual(len(saved), 28)
        totals, scores = audit.summary(saved)
        self.assertEqual(totals["author"], [31, 84879])
        self.assertEqual(scores["search"], [[6, 7], [8, 8]])
