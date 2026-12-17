"""Held-out checks for the locally authored report exercise."""
import unittest
from report import Report
from listeners import Capture


class Sink:
    def __init__(self):
        self.written = []

    def write(self, value):
        self.written.append(value)


class Checks(unittest.TestCase):
    def test_basic(self):
        a, b = Sink(), Sink()
        r = Report(a)
        r.line("old")
        self.assertIs(r.redirect(b), a)
        self.assertIs(r.writer, b)
        r.line("new")
        self.assertEqual((a.written, b.written), (["old\n"], ["new\n"]))

    def test_active(self):
        a, b = Sink(), Sink()
        r = Report(a)
        trace = Capture(r)
        trace.start()
        r.line("1")
        self.assertIs(r.redirect(b), a)
        r.line("2")
        trace.stop()
        r.line("3")
        self.assertEqual(trace.lines, ["1\n", "2\n"])
        self.assertEqual((a.written, b.written), (["1\n"], ["2\n", "3\n"]))

    def test_ownership(self):
        a, b = Sink(), Sink()
        logged = []
        b.write = logged.append
        r = Report(a)
        trace = Capture(r)
        trace.start()
        r.redirect(b)
        trace.stop()
        a.write("outside")
        b.write("plugin")
        r.line("after")
        self.assertEqual(trace.lines, [])
        self.assertEqual(a.written, ["outside"])
        self.assertEqual(logged, ["plugin", "after\n"])

    def test_repeat(self):
        a, b = Sink(), Sink()
        r = Report(a)
        trace = Capture(r)
        trace.start()
        self.assertIs(r.redirect(a), a)
        r.line("1")
        r.redirect(b)
        r.line("2")
        self.assertIs(r.redirect(a), b)
        r.line("3")
        trace.stop()
        self.assertEqual(trace.lines, ["1\n", "2\n", "3\n"])
        self.assertEqual((a.written, b.written), (["1\n", "3\n"], ["2\n"]))
