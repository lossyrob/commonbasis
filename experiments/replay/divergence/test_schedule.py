import unittest

if __package__:
    from .check import check
    from .score import replay, summarize
else:
    from check import check
    from score import replay, summarize


class Scheduling(unittest.TestCase):
    def test_counts(self):
        for name, setup, pairs, first, more, touches in [
            ("saleor", 94, 761, 7, 4, 95), ("kafka", 624, 13405, 22, 17, 313),
        ]:
            self.assertEqual(check(name), setup + pairs)
            row = summarize(name, "overlap")
            self.assertEqual((row["setup"], row["pairs"], row["first"], row["further"],
                              row["checks"], row["same"]),
                             (setup, pairs, first, more, touches, first + more))

    def test_already_blocked(self):
        row = summarize("kafka", "clean")
        self.assertEqual((row["checks"], row["same"], row["immediate_first"]), (164, 22, 22))
        self.assertEqual(row["later"], 0)

    def test_debt(self):
        row = summarize("kafka", "queue")
        self.assertEqual((row["checks"], row["same"], row["later"]), (307, 35, 4))
        self.assertEqual(row["delay_69218"], 1)

    def test_paid_observations_only(self):
        date = "2025-01-01T00:00:00Z"
        landing = {"landings": [("a", date), ("b", "2025-01-01T00:01:00Z")]}
        rows = [[1, "", date, 2, "", "", 0, [(0, 3, 0)]],
                [2, "", date, 2, "", "", 0, [(0, 1, 1), (1, 1, 2)]]]
        # The second proposal was skipped. Its first conflict cannot prevent a check.
        result = replay(landing, rows, "clean", limit=1)
        self.assertEqual((result["checks"], result["late_first"], result["same"]), (2, 1, 1))

    def test_no_reviving_ended_window(self):
        date = "2025-01-01T00:00:00Z"
        ticks = {"landings": [("a", date), ("b", "2025-01-01T00:00:10Z")]}
        rows = [[1, "", date, 2, "", "", 0, [(0, 2, 0)]],
                [2, "", date, 1, "", "", 0, [(0, 1, 1)]]]
        result = replay(ticks, rows, "queue", limit=1)
        self.assertEqual((result["checks"], result["first"], result["later"]), (1, 1, 0))
