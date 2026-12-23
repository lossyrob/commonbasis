"""Small independent fixtures for the Crank 17 link comparison."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from consumers.links import plan, resolve


class SourceUses(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "docs").mkdir()
        self.target = "docs/account.md"
        self.revision = "1" * 40
        (self.root / "docs/page.md").write_text(
            "[question](account.md)\n"
            "[result](../docs/account.md#finding)\n"
            "[other](../account.md)\n"
            "```\n[example](account.md)\n```\n", encoding="utf-8")
        (self.root / "index.md").write_text(
            f"[old](https://github.com/lossyrob/simplex/blob/{self.revision}/{self.target}#L1-L2)\n"
            "[procedure](docs/account.md#steps)\n", encoding="utf-8")

    def pinned(self, version, path):
        self.assertEqual((version, path), (self.revision, self.target))
        return "## Finding\nObserved.\n"

    def test_both_repository_names_keep_the_exact_pin(self):
        for name in ("simplex", "commonbasis"):
            url = f"https://github.com/lossyrob/{name}/blob/{self.revision}/{self.target}#L1"
            self.assertEqual(resolve("index.md", url), (self.target, self.revision, "L1"))
            self.assertIsNone(resolve("index.md", url.replace(f"/{name}/", f"/{name}-copy/")))

    def test_group_repairs_but_keep_locations_and_pin(self):
        uses, repairs, inspect, _ = plan(self.root, self.target, self.pinned)
        self.assertEqual(len(uses), 4)
        self.assertEqual(repairs, {("", self.target, ""):
                         {"docs/page.md:1", "docs/page.md:2", "index.md:2"}})
        self.assertEqual(inspect, [])

    def test_repair_only_broken_heading_and_short_pinned_range(self):
        (self.root / self.target).write_text("## Finding\n", encoding="utf-8")
        _, repairs, _, _ = plan(self.root, self.target, lambda *_: "one line")
        self.assertEqual(repairs, {
            ("", self.target, "steps"): {"index.md:2"},
            (self.revision, self.target, "L1-L2"): {"index.md:1"},
        })

    def test_withdrawal_reaches_beyond_exact_heading(self):
        (self.root / self.target).write_text("## Finding\n## Steps\n", encoding="utf-8")
        uses, repairs, inspect, exact = plan(self.root, self.target, self.pinned, "finding")
        self.assertEqual(repairs, {})
        self.assertEqual(inspect, uses)
        self.assertEqual([u.location for u in exact], ["docs/page.md:2"])
        self.assertEqual(len(inspect), 4)
