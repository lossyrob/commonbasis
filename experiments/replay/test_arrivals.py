"""Cross-issue evidence and chronology checks with no downloads."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from kafka.arrivals import CASES, build, leads
from kafka.audit_arrivals import receipts, timeline
from kafka.reader import answer, run


def notice(i, number, title, body, key=None):
    return (f"{i:02d}", str(i), key or f"{i:010d}",
            f"[jira] [Created] (KAFKA-{number}) {title}", body)


EARLY, LATE = CASES["6783"]
START = notice(1, 6783, "timeout", "client.poll(10)", EARLY)
LINK = notice(2, 5697, "shutdown", "Reported\n> client.poll blocks")
NOW = notice(3, 5697, "shutdown", "Reopened\n> client.poll blocks", LATE)
FUTURE = notice(4, 6783, "resolved", "Explicitly linked")
ROWS = [START, LINK, NOW, FUTURE]


class Arrivals(unittest.TestCase):
    def test_date_boundaries_and_common_inputs(self):
        draft = build(ROWS, "6783", "draft")
        self.assertEqual(list(draft["messages"]), [EARLY])
        views = [build(ROWS, "6783", s, "earlier note") for s in
                 ("search", "note", "titles", "calls")]
        for view in views:
            self.assertEqual(view["task"], views[0]["task"])
            self.assertEqual(view["messages"], views[0]["messages"])
            self.assertNotIn(FUTURE[2], json.dumps(view))
            self.assertEqual(answer(view, ["find", "earlier note"]), "No match.")
        self.assertNotIn("earlier note", views[0]["entry"])
        self.assertNotIn(LATE, views[2]["entry"])
        self.assertIn(LATE, views[3]["entry"])
        self.assertNotIn(LINK[2], views[3]["entry"])
        for bad in (ROWS[1:], ROWS[:2], ROWS[::-1], ROWS + [FUTURE]):
            with self.assertRaises(ValueError):
                build(bad, "6783", "search")

    def test_sparse_status_needs_an_independent_reason_to_revisit(self):
        self.assertEqual(list(timeline(ROWS)), [
            (LINK[2], LINK[2], None, None),
            (LATE, LATE, None, LINK[2])])
        bare = (*NOW[:4], "Reopened")
        self.assertEqual(leads(START, [LINK, bare], calls=True), [])
        self.assertEqual(leads(START, [LINK, bare], calls=True, history=True), [(bare, LINK)])
        self.assertEqual(leads(START, [bare], calls=True, history=True), [])

    def test_cap_and_distinct_identifiers(self):
        incoming = [notice(i, i, "Timeout", "") for i in range(2, 9)]
        same = notice(9, 6783, "updated", "")
        incoming.append(same)
        hits = leads(START, incoming)
        self.assertEqual([a for a, b in hits], [same] + incoming[-2:-7:-1])
        incoming.append(notice(10, 8, "timeout", ""))
        self.assertEqual([a[0] for a, b in leads(START, incoming)], ["09","10","07","06","05","04"])
        other = [notice(11, 99, "shutdown", "client.polling and some.client.poll()")]
        self.assertEqual(leads(START, other, calls=True), [])
        self.assertEqual(leads(START, incoming + [LINK], calls=True)[1], (LINK, LINK))

    def test_short_budget_enforces_both_limits(self):
        for args, calls in [(["start"], 4), (["read", EARLY + ":0:20000"], 3)]:
            with TemporaryDirectory() as tmp:
                view = build(ROWS, "6783", "search", short=True)
                view["messages"][EARLY] += "x" * 20000
                root = Path(tmp)
                (root / "view.json").write_text(json.dumps(view))
                replies = [run(root, args) for _ in range(calls)]
                self.assertTrue(all(replies))
                self.assertLessEqual(sum(map(len, replies)), 24000)
                self.assertEqual(run(root, args), b"")

    def test_cohort_and_masked_scores(self):
        saved = receipts()
        self.assertEqual(len({r["id"] for r in saved.values()}), 20)
        self.assertEqual(sum(len(r["trace"]) for r in saved.values()), 126)
        for (n, stage, short), item in saved.items():
            self.assertLessEqual(len(item["answer"].split()), 110 if stage == "draft" else 180)
            if stage == "draft":
                self.assertIsNone(item["agreed"])
            elif n == "6884":
                self.assertEqual(item["agreed"], "--100")
            elif n == "6783" and (stage == "titles" or short and stage == "search"):
                self.assertEqual(item["agreed"], "00100")
            else:
                self.assertEqual(item["agreed"], "11100")
        for short, sums in [(False, dict(draft=18750, search=61665, note=74071,
                                         titles=64753, calls=41983)),
                            (True, dict(search=11797, titles=40072, calls=16467))]:
            for stage, size in sums.items():
                group = [r for (_, s, b), r in saved.items() if (stage, short) == (s, b)]
                self.assertEqual(sum(t["bytes"] for r in group for t in r["trace"]), size)
