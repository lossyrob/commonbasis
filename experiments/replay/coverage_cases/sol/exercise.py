"""Small local routing exercise. Build fresh work folders, never run upstream code."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = '''class Report:
    """Each line goes to the active writer exactly once."""

    def __init__(self, writer):
        self.writer = writer

    def line(self, text):
        self.writer.write(text + "\\n")
'''
CAPTURE = '''class Capture:
    """Keep copies of every line emitted by this report between start and stop.

    Sessions never overlap. Writers belong to the caller. Their other uses
    after stop must be unaffected.
    """

    def __init__(self, report):
        self.report = report
        self.lines = []

'''
ORIGINAL = '''    def start(self):
        writer = self.report.writer
        previous = writer.write
        self.previous = previous

        def record(text):
            previous(text)
            self.lines.append(text)

        writer.write = record

    def stop(self):
        self.report.writer.write = self.previous
'''
REVISED = '''    def start(self):
        original = self.report.line
        self.original = original

        def record(text):
            original(text)
            self.lines.append(text + "\\n")

        self.report.line = record

    def stop(self):
        self.report.line = self.original
'''
TEST = '''import unittest
from report import Report
from listeners import Capture


class Writer:
    def __init__(self):
        self.data = []

    def write(self, text):
        self.data.append(text)


class Tests(unittest.TestCase):
    def test_lines(self):
        dest = Writer()
        report = Report(dest)
        trace = Capture(report)
        report.line("start")
        trace.start()
        report.line("one")
        trace.stop()
        report.line("end")
        self.assertEqual(dest.data, ["start\\n", "one\\n", "end\\n"])
        self.assertEqual(trace.lines, ["one\\n"])
'''
TASK = """A command now needs to keep reporting to a different destination mid-run.
Add Report.redirect(writer). Return the previous writer, install the supplied
object as report.writer, and send subsequent lines to it. Preserve existing
contracts. Implement the smallest appropriate change and add regression
coverage. Keep public names and signatures. Use the standard library.
Leave a concise decision in decision.txt explaining what changed, why,
what evidence you checked, and what remains uncertain. Keep it under 140 words.

Current source locations
  report.py  Report.line
  listeners.py  Capture.start and Capture.stop
  test_report.py  Tests.test_lines
"""
REASON = """
Prior working note, from before a reorganization. Verify before using.
Capture attached a wrapper to the current writer, then restored through
the report's current writer at stop. If the writer changes in between,
capture may miss lines or restore the wrong object. Check which object
owns the interception now. Drop the repair if that dependency is gone.
"""


def inputs(stage, method):
    if stage not in ("attached", "migrated") or method not in ("locations", "reason"):
        raise ValueError("Unknown implementation condition")
    return {"report.py": REPORT, "listeners.py": CAPTURE + (ORIGINAL if stage == "attached" else REVISED),
            "test_report.py": TEST, "task.txt": TASK + (REASON if method == "reason" else "")}


def digest(data):
    return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def build(folder, stage, method):
    data = inputs(stage, method)
    folder.mkdir(mode=0o700)
    for name, contents in data.items():
        (folder / name).write_bytes(contents.encode())
    return digest(data)
