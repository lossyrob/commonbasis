"""Offline checks of the inputs and assumptions behind the optional CLI replay."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from returning.replay import ARCHIVE, HANDOFF, Project, inputs, pinned
from returning.scope import matches


INTAKE = Path(__file__).parent / "intake"


class Returning(unittest.TestCase):
    def test_sources_and_scope(self):
        case, rows = inputs(INTAKE)
        self.assertEqual(len(case["items"]), 3)
        self.assertEqual([r["relation"] for r in rows],
                         [None, None, {"corroborates": 1},
                          {"corroborates": 2}, {"corroborates": 2}])
        self.assertEqual(rows[3]["source_revision"], case["items"][1]["source_revision"])
        self.assertEqual(rows[2]["source_revision"],
                         sha256((ARCHIVE / "acceptance.txt").read_bytes()).hexdigest())

    def test_input_identity_is_independent_of_the_locator_map(self):
        data = (INTAKE / "records/client.json").read_bytes()
        row = json.loads(data)
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "client.json"
            file.write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
            self.assertEqual(pinned(file, HANDOFF), row)
            item = row["items"][2]
            old = item["source"]
            item["source"] = "other-team/records/metadata.jsonl"
            paths = row["archive_paths"]
            paths[item["source"]] = paths.pop(old)
            file.write_text(json.dumps(row), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "pinned"):
                pinned(file, HANDOFF)
            file.write_bytes(data.replace(b'"items":', b'"items": [], "items":', 1))
            with self.assertRaisesRegex(ValueError, "duplicate"):
                pinned(file, HANDOFF)

    def test_do_not_credit_a_different_binary(self):
        row = inputs(INTAKE)[1][0]

        def command(*args, **kwargs):
            if args[0] == "project":
                return {"id": "study"}
            return {"client_build": "replacement"}

        with self.assertRaisesRegex(ValueError, "build changed"):
            Project(command, "handoff", "initial").submit(row)

    def test_title_search_depends_on_the_words_that_were_visible(self):
        names = {"JSONField", "ManyToManyField"}
        self.assertTrue(matches("Unexpected value in jsonfield", names))
        self.assertFalse(matches("JSON field update", names))
        self.assertFalse(matches("CustomJSONField", names))
