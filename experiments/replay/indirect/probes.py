"""Copy into the disposable project as checks.py. Never give to participants."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from kafka import audit_arrivals, audit_behavior, behavior, maintenance, reader, source_reader

A, B = "abcde12345", "98765abcde"
NAME = "A.py"


def record(module, data, calls, answer=A):
    raw = json.dumps(data, ensure_ascii=False).encode()
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "view.json").write_bytes(raw)
        for args in calls:
            module.run(root, args)
        trace = list(map(json.loads, (root / "trace.jsonl").read_bytes().splitlines()))
    return dict(id="trial", answer=answer, stage="draft", proposal="229",
                condition="search", view_sha256=sha256(raw).hexdigest(), trace=trace)


def source_data():
    return dict(behavior.view({NAME: "  one\n  second value\n三"}, "search"), editor=True)


def mail():
    return dict(task="Investigate", opening=B, messages={A: "π before", B: "opening"},
                compact=True)


def read_mail(data):
    return record(reader, data, [["start"], ["read", A + ":1:3"]])


def verify(data, answer):
    # Script imports are local to the original standalone audit.
    sys.path.insert(0, str(Path("kafka").resolve()))
    try:
        import audit
    finally:
        sys.path.pop(0)
    item = record(reader, data, [["start"]] + [["find", "no match"]] * 6 + [["read", A]], answer)
    base = {k: data[k] for k in ("messages", "task", "opening")}
    pin = sha256(json.dumps(base, ensure_ascii=False).encode()).hexdigest()
    with TemporaryDirectory() as folder, patch.dict(audit.INPUTS, {"229": pin}):
        path = Path(folder) / "view.json"
        path.write_bytes(json.dumps(data, ensure_ascii=False).encode())
        return audit.verify(path, item)[1]


class Lines(unittest.TestCase):
    def test_display(self):
        data = source_data()
        read = source_reader.answer(data, ["read", "A.py:1-3"])
        self.assertEqual(read, "A.py\nL1   one\nL2   second value\nL3 三")
        find = source_reader.answer(data, ["find", "*", "second"])
        self.assertEqual(find, "A.py\nL2 second value")
        data["editor"] = False
        self.assertEqual(source_reader.answer(data, ["read", "A.py:1-1"]), "A.py\n1   one")

    def test_lines(self):
        data = source_data()
        item = record(source_reader, data, [["start"], ["read", "A.py:1-2"]])
        self.assertEqual(audit_behavior.replay(data, item),
                         {(NAME, 1, "one"), (NAME, 2, "second value")})

    def test_first(self):
        data = source_data()
        item = record(source_reader, data, [["start"], ["find", "*", "second"], ["read", "A.py:2-3"]])
        calls = {}
        audit_behavior.replay(data, item, first_calls=calls)
        self.assertEqual(calls, {(NAME, 2, "second value"): 2, (NAME, 3, "三"): 3})

    def test_changed(self):
        data = source_data()
        item = record(source_reader, data, [["start"], ["read", "A.py:1-2"]])
        item["trace"][1]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            audit_behavior.replay(data, item)


class Messages(unittest.TestCase):
    def test_display(self):
        data = mail()
        self.assertEqual(reader.answer(data, ["read", A + ":1:3", B]),
                         A + " [1/8]\n be\n\n" + B + " [0/7]\nopening")
        data["compact"] = False
        self.assertEqual(reader.answer(data, ["read", A]), A + " [0 of 8]\nπ before")

    def test_arrivals(self):
        data = mail()
        self.assertEqual(audit_arrivals.replay(data, read_mail(data)), ({A: 2}, []))

    def test_maintenance(self):
        data = mail()
        item = read_mail(data)
        self.assertEqual(maintenance.replay(data, item),
                         (sum(s["bytes"] for s in item["trace"]), None))

    def test_original_audit(self):
        self.assertEqual(verify(mail(), A), [])

    def test_mention(self):
        data = mail()
        item = record(reader, data, [["start"], ["find", "*", "before"]], B)
        with self.assertRaises(ValueError):
            maintenance.replay(data, item)

    def test_legacy(self):
        data = mail()
        del data["compact"]
        data["messages"][A] += "\n" + B + " [0/7]\nopening"
        item = record(reader, data, [["start"], ["read", A]], B)
        self.assertEqual(audit_arrivals.replay(data, item), ({A: 2}, [B]))
        with self.assertRaises(ValueError):
            maintenance.replay(data, item)
        # Opening is exempt in the third audit. Use another cited ID.
        other = "a1b2c3d4e5"
        data["messages"][other] = "another"
        data["messages"][A] += "\n" + other + " [0/7]\nanother"
        self.assertEqual(verify(data, other), [other])
