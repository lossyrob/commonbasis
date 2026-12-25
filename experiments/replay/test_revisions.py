"""Check the scope and omissions of the 2024 release comparison."""
import unittest

from revisions import extract, replay


class Revisions(unittest.TestCase):
    def test_archive(self):
        rows = replay.read("pulls")
        self.assertEqual(len({(p["feed"], p["pr"]) for p in rows}), len(rows))
        self.assertEqual(len({p["feed"] for p in rows}), 8)
        blobs = set()
        for p in rows:
            self.assertTrue(p["merged"].startswith("2024-"))
            self.assertLessEqual(p["opened"], p["merged"])
            self.assertTrue(p["commits"])
            for sha, blob, *_ in [*p["commits"], p["landing"]]:
                self.assertRegex(sha, r"^[a-f0-9]{40}$")
                self.assertRegex(blob, r"^[a-f0-9]{40}$")
                blobs.add(blob)
        data = replay.read("recipes")
        self.assertEqual(len(data), len(blobs))
        self.assertEqual({r["blob"] for r in data}, blobs)
        self.assertEqual(len(blobs), 168)
        for record in data:
            self.assertRegex(record["source"], r"^[a-f0-9]{64}$")
            self.assertNotEqual("omitted" in record, "terms" in record)

    def test_digest_and_coverage(self):
        src = (b'{% set version = "1.0" %}\nsource:\n  sha256: ' + b"1"*64 +
               b'\nrequirements:\n  run:\n    - my_lib >=1.2,<3\n    - other >=2\n')
        info = dict(name="example", version="1.0")
        info["requires_dist"] = ["my-lib<3,>=1.3", "other>=2.0; python_version < '3.9'"]
        archive = dict(packagetype="sdist", digests=dict(sha256="0"*64))
        dist = dict(info=info, urls=[archive])
        self.assertEqual(extract.extract("example", src, dist)["omitted"], "no matching source")
        archive["digests"]["sha256"] = "1"*64
        item = extract.extract("example", src, dist)
        self.assertEqual(replay.scope(item, False), {})
        self.assertEqual(replay.scope(item, True), {"my-lib": ((1, 2), (1, 3), "3")})
        info["requires_dist"][0] = "my-lib<4,>=1.3"
        self.assertEqual(extract.extract("example", src, dist)["terms"], {})
        self.assertEqual(replay.numeric("2.10.0"), replay.numeric("2.10"))

    def test_declared_and_extended_scopes(self):
        for capped, size, count, obsolete in [(False, 362, 1, 1), (True, 513, 6, 2)]:
            d = replay.summarize(capped)
            actual = d["counts"]
            self.assertEqual([actual[k] for k in ("pulls", "commits", "at merge compared",
                                                   "pairs at merge")], [109, 283, 79, size])
            self.assertEqual([actual["at merge " + k] for k in
                              ("multi-output", "no matching source", "no pair")], [21, 5, 4])
            self.assertEqual(len(d["cases"]["landed"]), count)
            self.assertCountEqual(d["cases"]["head differs"], ["jupyterlab#392", "notebook#159"])
            policies = d["policies"]
            self.assertEqual([policies[p]["checks"] for p in replay.POLICIES],
                             [109, 126, 130, 151, 180, 283, 109])
            version = policies["version"]
            self.assertEqual(version["obsolete"], obsolete)
            self.assertEqual(version["no comparison"], 4)
            self.assertEqual(version["missed"], int(capped))
            for name in ("last", "inputs", "recipe", "every"):
                self.assertEqual(policies[name]["same comparisons"], 79)
                self.assertEqual(policies[name]["current discrepancy"], count)
        self.assertEqual(d["cases"]["version missed"], ["jupyterlab#432"])
        self.assertCountEqual(d["cases"]["version obsolete"], ["jupyterlab#453", "jupyterlab#428"])
