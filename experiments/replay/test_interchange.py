"""Compare membership only on valid input, independent of rendered output."""
from copy import deepcopy
import unittest

from independent import ids
from view import GUIDE, load, select


def cases():
    rows = load(GUIDE)
    yield "guide", rows
    for key, field in [("s5", "recorded_at"), ("s4", "text"), ("s5", "text")]:
        changed = deepcopy(rows)
        row = next(r for r in changed if r["id"] == key)
        if field == "text":
            del row[field]
            row["gap"] = "Missing text"
        else:
            row[field] = None
        yield key + "/" + field, changed


class Interchange(unittest.TestCase):
    def test_reject_mixed_time_formats_before_comparing(self):
        cutoff = "2026-01-12T09:22:00Z"
        for reader in [ids, select]:
            with self.assertRaises(ValueError):
                reader(load(GUIDE), "historical", cutoff.lower())
            for key in ("available_at", "recorded_at"):
                rows = load(GUIDE)
                row = next(r for r in rows if r["id"] == "s4")
                row[key] = row[key].lower()
                with self.assertRaises(ValueError):
                    reader(rows, "historical", cutoff)

    def test_two_readers_select_the_same_inputs(self):
        for label, rows in cases():
            for minute in range(41):
                at = f"2026-01-12T09:{minute:02d}:00Z"
                for mode in ("historical", "reconstruct"):
                    with self.subTest(history=label, at=at, mode=mode):
                        supplied = select(rows, mode, at)
                        self.assertEqual(ids(rows, mode, at), sorted(r["id"] for r in supplied))
                        for row in supplied:
                            if row["kind"] == "assertion":
                                omit = [row["id"]]
                                reduced = select(rows, mode, at, omit)
                                self.assertEqual(ids(rows, mode, at, omit),
                                                 sorted(r["id"] for r in reduced))
