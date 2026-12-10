import unittest
from datetime import date, datetime, timedelta

from pmcopilot.anomalies import anomaly_readout, find_anomalies, weekly_active_users
from pmcopilot.events import Event

W0 = date(2026, 9, 7)  # Monday


def week(n):
    return datetime.combine(W0 + timedelta(weeks=n), datetime.min.time())


class WeeklyTests(unittest.TestCase):
    def test_counts_distinct_users_per_week(self):
        events = [
            Event("a", "app_open", week(0)), Event("a", "app_open", week(0) + timedelta(days=1)),
            Event("b", "app_open", week(0)), Event("a", "app_open", week(1)),
        ]
        self.assertEqual(weekly_active_users(events), {W0: 2, W0 + timedelta(weeks=1): 1})


class AnomalyTests(unittest.TestCase):
    def test_flags_spike_and_drop(self):
        weekly = {W0 + timedelta(weeks=i): v for i, v in enumerate([100, 100, 100, 160, 100, 40])}
        flags = find_anomalies(weekly, window=3, threshold=0.25)
        by_week = {f["week"]: f for f in flags}
        self.assertEqual(by_week[(W0 + timedelta(weeks=3)).isoformat()]["direction"], "up")
        self.assertEqual(by_week[(W0 + timedelta(weeks=5)).isoformat()]["direction"], "down")

    def test_steady_weeks_not_flagged(self):
        weekly = {W0 + timedelta(weeks=i): 100 for i in range(6)}
        self.assertEqual(find_anomalies(weekly), [])

    def test_first_window_weeks_skipped(self):
        weekly = {W0 + timedelta(weeks=i): v for i, v in enumerate([10, 500])}
        self.assertEqual(find_anomalies(weekly, window=3), [])

    def test_readout(self):
        self.assertIn("No unusual", anomaly_readout([]))
        flags = find_anomalies({W0 + timedelta(weeks=i): v for i, v in enumerate([100, 100, 100, 40])})
        text = anomaly_readout(flags)
        self.assertIn("down", text)
        self.assertIn("Sharpest move", text)


if __name__ == "__main__":
    unittest.main()
