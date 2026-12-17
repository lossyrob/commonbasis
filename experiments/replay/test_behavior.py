"""Checks for the personal Kafka shutdown study. No downloads needed."""
from hashlib import sha256
import io
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest

from kafka import audit_behavior, behavior, shutdown, source_reader


class BehaviorTest(unittest.TestCase):
    def test_archive_scope(self):
        rev = behavior.REVISIONS["before"]
        with TemporaryDirectory() as folder:
            root = Path(folder)
            with tarfile.open(root / (rev + ".tar.gz"), "w:gz") as archive:
                for name in ("clients/src/main/A.java", "streams/src/test/B.java",
                             "clients/src/README", "other/src/private.java"):
                    member = tarfile.TarInfo("kafka-" + rev + "/" + name)
                    member.size = 1
                    archive.addfile(member, io.BytesIO(b"x"))
            self.assertEqual(behavior.sources(root, "before"),
                             {"clients/src/main/A.java": "x", "streams/src/test/B.java": "x"})

    def test_only_earlier_material_varies(self):
        notes = ["evidence", "dependency", "behavior"]
        files = {"a/A.java": "class A {}"}
        for layer, count in behavior.LAYERS.items():
            data = behavior.view(files, layer, notes)
            self.assertEqual(data["sources"], files)
            self.assertEqual(data["task"], behavior.WORK)
            self.assertEqual(data["notes"][1:], notes[:count])
            self.assertEqual(bool(data["notes"]), bool(count))
        with self.assertRaises(ValueError):
            behavior.view(files, "behavior", notes[:2])

    def test_budget_and_truncation(self):
        data = behavior.view({"a/A.java": "土" * 5000}, "search")
        with TemporaryDirectory() as folder:
            root = Path(folder) / "desk"
            behavior.write(root, data)
            outputs = [source_reader.run(root, ["read", "A.java:1-1"]) for _ in range(6)]
            self.assertTrue(all(x.decode().endswith("[truncated]\n") for x in outputs[:-1]))
            self.assertTrue(all(len(x) <= source_reader.PAGE for x in outputs))
            self.assertLessEqual(sum(map(len, outputs)), source_reader.LIMIT)
            self.assertEqual(outputs[-1], b"")
            root = Path(folder) / "short"
            behavior.write(root, data)
            for _ in range(source_reader.CALLS):
                self.assertTrue(source_reader.run(root, ["files", "A"]))
            self.assertFalse(source_reader.run(root, ["files", "A"]))

    def test_exact_returned_lines_and_digest(self):
        data = behavior.view({"a/A.java": "start();\nclose();"}, "search")
        with TemporaryDirectory() as folder:
            root = Path(folder) / "desk"
            behavior.write(root, data)
            for args in (["start"], ["find", "A.java", "close"]):
                source_reader.run(root, args)
            item = dict(view_sha256=sha256(behavior.encode(data)).hexdigest(),
                        trace=list(map(json.loads, (root / "trace.jsonl").read_bytes().splitlines())))
        self.assertEqual(audit_behavior.replay(data, item), {("a/A.java", 2, "close();")})
        item["trace"][1]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            audit_behavior.replay(data, item)

    def test_saved_readings(self):
        saved = audit_behavior.receipts()
        queries = [q for r in saved.values() for q in r["trace"]]
        self.assertEqual((len(queries), sum(q["bytes"] for q in queries)), (87, 397976))
        scores = [a["scores"] for r in saved.values() for a in r["answers"] if a["scores"]]
        self.assertEqual(scores, [["111100", "111100"]] * 16)

    def test_a_pass_can_miss_discovery(self):
        overlap = ("enter", "close", "return")
        self.assertIn(shutdown.CLOSER, shutdown.misses(("close", "joined"), overlap))
        self.assertTrue(shutdown.misses(("enter", "close", "joined"), overlap))
        self.assertFalse(shutdown.misses(overlap, overlap))

    def test_call_and_signal_are_distinct(self):
        trigger = ("enter", "signal", "return")
        observed = ("enter", "close", "return", "joined")
        self.assertEqual(shutdown.misses(observed, trigger),
                         [("enter", "close", "return", "signal", "exit", "joined")])
        self.assertFalse(shutdown.misses(("enter", "close", "signal", "return"), trigger))
        with self.assertRaises(ValueError):
            shutdown.misses(("signal", "close"), trigger)
