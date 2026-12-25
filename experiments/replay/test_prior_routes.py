"""Check saved CommonBasis reads against a plain source list and dated controls."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import json
import re
import unittest

from routes.audit import capture, measure


def time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class Routes(unittest.TestCase):
    def test_capture(self):
        data = (Path(__file__).parent / "routes" / "capture.json").read_bytes()
        self.assertEqual(sha256(data.replace(b"\r\n", b"\n")).hexdigest(),
                         "d36d19b9914728e34375fdf016019f262cd20b42fa9a4935060539dcdae47cd7")
        first, second = capture()
        self.assertEqual(first["end"], second["start"])
        for visit, counts in zip((first, second), ((5, 10, 55, 19), (9, 18, 14, 7))):
            rows = visit["arrivals"]
            self.assertEqual((visit["revision"], visit["through"], len(rows),
                              len({e["parent"] for e in rows})), counts)
            self.assertEqual(len(visit["sources"]), 5)
            for e in rows:
                self.assertTrue(visit["start"] < e["at"] <= e["updated"] <= visit["end"])
                self.assertTrue(e["url"].startswith(e["parent"] + "#issuecomment-"))

    def test_release_text(self):
        data = (Path(__file__).parent / "routes" / "release.json").read_bytes()
        self.assertEqual(sha256(data.replace(b"\r\n", b"\n")).hexdigest(),
                         "ff4dc51c16d17d9e50f4c3ad97e1515874e89d9354b90df20060fdb32d03266a")
        r = json.loads(data)
        self.assertLessEqual(r["published_at"], r["updated_at"])
        self.assertLess(r["updated_at"], r["opened"])
        self.assertEqual(r["opened"], capture()[0]["pulls"][0]["created"])
        self.assertEqual(r["release_lookup"][0], [])
        self.assertEqual(len(r["results"]), 36)
        self.assertEqual(len({row[0] for row in r["results"]}), 36)
        self.assertEqual(sum(row[2] for row in r["results"]), 2722)
        for number, text, _, exact, _, local, document in r["results"]:
            self.assertEqual(exact, [])
            self.assertEqual(text, local)
            self.assertEqual(text, ["mobile-toolbar-flake"] if number == 16409 else [])
            self.assertEqual(document, bool(text))

    def test_lookup_equivalence(self):
        for prior in capture():
            seen = set()
            for group in ("lookups", "contrast"):
                for address, (ids, size) in prior[group].items():
                    self.assertNotIn(address, seen)
                    seen.add(address)
                    self.assertGreater(size, 0)
                    self.assertEqual(sorted(ids), sorted(
                        key for key, urls in prior["sources"].items() if address in urls))
            self.assertEqual(len(seen), 97)

    def test_search_and_followup(self):
        totals = {}
        for method in ("exact", "parent", "mentions", "body"):
            result = Counter()
            for visit in capture():
                pairs, counts = measure(visit, visit, method)
                result.update(counts)
                if method == "mentions":
                    self.assertEqual(pairs, measure(visit, visit, "parent")[0])
            totals[method] = tuple(result[k] for k in (
                "selected", "material", "possible", "queries", "query_bytes", "trace_bytes"))
        self.assertEqual(totals, {
            "exact": (0, 0, 0, 69, 5175, 0),
            "parent": (7, 5, 1, 26, 2023, 10231),
            "mentions": (7, 5, 1, 29, 2275, 10231),
            "body": (8, 6, 1, 30, 2377, 14417),
        })
        first, second = capture()
        self.assertEqual(measure(first, second, "exact")[1]["selected"], 4)
        self.assertEqual(measure(second, first, "body")[1]["selected"], 1)

    def test_sensitivity(self):
        material = set()
        reached = set()
        for batch, visit in enumerate(capture()):
            for row in visit["ratings"]:
                if row["strength"] == "material":
                    material.add((batch, row["index"], row["claim"]))
            pairs, _ = measure(visit, visit, "parent")
            reached.update((batch, i, key) for i, key in pairs)
        self.assertEqual(len(material), 8)
        self.assertEqual(len({p[:2] for p in material}), 7)
        self.assertEqual(material - reached, {
            (0, 12, "mobile-toolbar-flake"), (1, 13, "file-menu-kernel-shutdown"),
            (1, 7, "release-baselines")})
        # A historical citation is an address. It cannot establish the action is current.
        first, second = capture()
        for a in (first, second):
            self.assertIn("Reopen" if a is second else "Confirm", a["standing_check"])
            self.assertIn("Reopen" if a is second else "Recheck", a["doc_toolbar"])

    def test_ordinary_routes(self):
        first, second = capture()
        upgrade, guide, later = first["pulls"]
        restore, = second["pulls"]
        for p in (upgrade, guide, later, restore):
            def words(t):
                return re.findall("[a-z]+", t.lower())[:3]
            self.assertTrue(all(words(title) == words(p["title"]) for _, title in p["previous"]))
            numbers = [n for n, _ in p["previous"]]
            self.assertEqual(numbers, sorted(numbers))
        self.assertEqual([len(p["previous"]) for p in (upgrade, guide, later, restore)],
                         [22, 0, 23, 0])
        self.assertEqual(upgrade["previous"][-1][0], 7378)
        self.assertEqual(later["previous"][-1][0], 7416)
        self.assertEqual(later["references"], [])
        link, = upgrade["previous_links"]
        self.assertTrue(link["at"] < upgrade["created"])
        self.assertEqual(link["to"], first["arrivals"][13]["parent"])
        self.assertIn(link["to"], first["sources"]["mobile-toolbar-flake"])
        self.assertIn(restore["body"][0], second["sources"]["file-menu-kernel-shutdown"])
        self.assertEqual((time(second["arrivals"][13]["at"]) -
                          time(restore["created"])).total_seconds(), 15)
        history = json.loads((Path(__file__).parent / "toolbar" / "evidence.json")
                             .read_bytes())["history"]
        self.assertEqual(upgrade["created"], history["opened"])
        self.assertEqual((time(first["arrivals"][13]["at"]) -
                          time(history["merged"])).total_seconds(), 7189)
