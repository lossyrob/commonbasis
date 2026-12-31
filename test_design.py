"""Semantics of design readings. Packed two-store checks live in tests/design_case.py."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import UUID

import design
from investigate import digest
import upkeep


def receipt(n):
    return str(UUID(int=n))


def row(n, idea="storage", *, version=1, previous=None, conditions=None):
    value = dict(kind="observation", subjects=["design/" + str(version), "idea:" + idea],
                 source="history#purpose", revision="1", passage="Keep an original", previous=previous,
                 conditions=conditions or [])
    finding = upkeep.finding(value)
    return dict(receipt=receipt(n), event=n, actor="author", reporter="test", reviews=[], whole_reviewed=False,
                digest=digest(finding), value=upkeep.decode(dict(finding=finding)), finding=None)


class Batches(unittest.TestCase):
    def test_split_preserves_cutoff_and_rejects_partial_results(self):
        keys = {str(i) for i in range(1025)}
        seen = []

        def read(pin, group, follow):
            self.assertEqual(pin, "cutoff")
            self.assertTrue(follow)
            seen.extend(group)
            self.assertLessEqual(len(group), 512)
            return dict(reports=[dict(event=3), dict(event=len(seen) + 3)], history=[dict(event=1)])

        host = SimpleNamespace(read=read)
        with self.assertRaises(ValueError):
            upkeep.catalog_round(host, "cutoff", keys, set(), {})
        self.assertFalse(seen)
        audit = dict(batch_keys=True)
        result = upkeep.catalog_round(host, "cutoff", keys, set(), audit)
        self.assertEqual(sorted(keys), seen)
        self.assertEqual(len(result["reports"]), 4)
        self.assertEqual(len(result["history"]), 1)
        with self.assertRaises(ValueError):
            upkeep.catalog_round(host, "cutoff", keys, set(range(8192)), audit)
        with patch.object(host, "read", side_effect=[result, ValueError("lost page")]):
            with self.assertRaisesRegex(ValueError, "lost page"):
                upkeep.catalog_round(host, "cutoff", keys, set(), audit)
        with patch.object(host, "read", side_effect=[result, dict(history=[dict(event=1, changed=True)])]):
            with self.assertRaises(ValueError):
                upkeep.catalog_round(host, "cutoff", keys, set(), audit)


class Design(unittest.TestCase):
    def setUp(self):
        self.project = str(UUID(int=526))
        self.pin = "at:" + self.project + ":0:8"
        self.rows = [row(i, "storage-" + str(i)) for i in range(1, 9)]
        self.page = dict(at=self.pin, records=self.rows, forks={}, gaps=[])
        trace = patch.object(design.stewardship, "trace", return_value=self.page)
        self.trace = trace.start()
        self.addCleanup(trace.stop)
        self.guard = SimpleNamespace(host=SimpleNamespace(project=self.project), can=lambda k: k == "catalog",
                                     initial=self.pin, seal=lambda name, data: digest([name, data]),
                                     authenticate=self.authenticate)

    def authenticate(self, name, data, seal):
        if self.guard.seal(name, data) != seal:
            raise ValueError("bad seal")

    def read(self, **kwargs):
        return design.handle(self.guard, dict(op="design", **kwargs))

    def test_empty_denied_and_unsupported(self):
        self.rows.clear()
        result = self.read(sources={"unavailable": None, "new": "v2"})
        self.assertEqual(result["coverage"]["unseen"], ["new", "unavailable"])
        self.assertIn("unavailable originals", result["gaps"])
        self.assertEqual(result["total"], 0)
        self.guard.can = lambda key: False
        with self.assertRaises(ValueError):
            self.read()
        self.trace.assert_called_once()

    def test_coverage_independent_of_rank(self):
        self.rows[-1] = row(8, "rollback", conditions=["by:reader", "commitment:proposal", "role:question"])
        first = self.read()
        self.assertEqual(first["items"][0]["event"], 1)
        last = design.handle(self.guard, first["next"])
        self.assertEqual(last["inventory"], first["inventory"])
        self.assertEqual(last["items"][-1]["event"], 8)
        self.assertIsNone(last["next"])
        question = self.read(question="Does rollback work?")
        self.assertEqual(question["items"][0]["event"], 8)
        self.assertEqual(question["inventory"], first["inventory"])
        target = self.read(idea="rollback", sources={"history#purpose": "2"})
        self.assertEqual(target["items"][0]["original"], "changed")
        self.assertEqual(target["coverage"]["reached"], 8)
        self.assertEqual(target["inventory"], first["inventory"])

    def test_cannot_promote_a_malformed_record(self):
        self.rows[:] = [row(1, version=2), row(2, conditions=["commitment:endorsed"]),
                        row(3, conditions=["role:purpose", "role:decision"]),
                        row(4, conditions=["commitment:deferred", "by:someone"]),
                        row(5, conditions=["role:unknown"])]
        result = self.read()
        self.assertEqual(len(result["gaps"]), 5)
        self.assertTrue(all(r["standing"] == "unsupported" and not r["idea"] for r in result["items"]))
        self.assertEqual(self.read(idea="storage")["total"], 0)

    def test_successor_does_not_resolve_disagreement(self):
        self.rows[:] = [row(1), row(2, previous=receipt(1)), row(3, previous=receipt(1))]
        self.page.update(forks={receipt(1): [receipt(2), receipt(3)]}, gaps=["competing successors"])
        result = self.read(idea="storage")
        self.assertTrue(all(c["standing"] == "fork" for c in result["items"]))
        self.assertEqual(len(result["items"][0]["replies"]), 2)
        self.rows[-1] = row(3, "new", previous=receipt(1))
        self.assertIn("successor changes idea " + receipt(3), self.read()["gaps"])

    def test_same_cutoff_reference_and_changed_source(self):
        initial = self.read()
        same = self.read(before=initial["ref"])
        self.assertFalse(same["changes"]["changed"])
        diff = self.read(before=initial["ref"], sources={"history#purpose": None})
        self.assertEqual(diff["changes"]["changed"], ["sources"])
        with self.assertRaises(ValueError):
            self.read(before=dict(initial["ref"], inventory="altered"))
        self.rows[-1] = row(8, "replacement")
        with self.assertRaises(ValueError):
            self.read(before=initial["ref"])

    def test_supplied_work_explains_a_gap_without_dispatch(self):
        entry = dict(idea="storage-1", state="served", by="reviewer", source="outside",
                     revision="r2", reason="Other team reported the recovery check.")
        records = [entry, dict(entry, state="misread", reason="That only checked the latest version.")]
        result = self.read(work=dict(reports=records))
        self.assertEqual(result["work"]["reports"], records)
        self.assertNotIn(entry["idea"], result["work"]["unmapped"])
        self.assertIn("storage-8", result["work"]["unmapped"])
        with self.assertRaises(ValueError):
            self.read(work=dict(reports=[dict(entry, state="deferred")]))
        for args in [dict(offset=-1), dict(offset=True), dict(offset=9), dict(path="/tmp/file"),
                     dict(idea=""), dict(work=dict(proposal=1)), dict(sources=["filename"])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.read(**args)


if __name__ == "__main__":
    unittest.main()
