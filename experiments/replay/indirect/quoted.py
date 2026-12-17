"""Exploratory follow-up prompted by m41. Runs alongside a local copy of checks.py."""
import unittest

from checks import A, B, audit_arrivals, mail, maintenance, reader, record, verify

OTHER = "0f1e2d3c4b"


class Quoted(unittest.TestCase):
    def test_quoted(self):
        for compact in (False, True):
            data = mail()
            data["compact"] = compact
            data["messages"][OTHER] = "another"
            stamp = "0/7" if compact else "0 of 7"
            data["messages"][A] = "He wrote\n" + OTHER + " [" + stamp + "]\nanother"
            item = record(reader, data, [["start"], ["read", A]], OTHER)
            with self.subTest(compact=compact, audit="arrivals"):
                self.assertEqual(audit_arrivals.replay(data, item), ({A: 2}, [OTHER]))
            with self.subTest(compact=compact, audit="maintenance"):
                with self.assertRaises(ValueError):
                    maintenance.replay(data, item)
            with self.subTest(compact=compact, audit="first"):
                self.assertEqual(verify(data, OTHER), [OTHER])

    def test_limit(self):
        data = mail()
        data["messages"][A] = B + "\n" + "é" * reader.PAGE
        item = record(reader, data, [["start"], ["read", A + ":0:20000", B]], B)
        self.assertEqual(audit_arrivals.replay(data, item), ({A: 2}, [B]))
