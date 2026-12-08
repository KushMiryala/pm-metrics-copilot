import unittest
from datetime import datetime, timedelta

from pmcopilot.events import Event
from pmcopilot.retention import retention

W1 = datetime(2026, 9, 7, 10, 0, 0)   # Monday
W2 = W1 + timedelta(weeks=1)
W3 = W1 + timedelta(weeks=2)


class RetentionTests(unittest.TestCase):
    def test_cohort_triangle(self):
        events = [
            Event("a", "app_open", W1), Event("a", "app_open", W2),
            Event("b", "app_open", W1),
            Event("c", "app_open", W2), Event("c", "app_open", W3),
        ]
        table = retention(events, weeks=3)
        self.assertEqual(table[W1.date().isoformat()]["size"], 2)
        self.assertEqual(table[W1.date().isoformat()]["retention"], [1.0, 0.5, 0.0])
        self.assertEqual(table[W2.date().isoformat()]["retention"], [1.0, 1.0, 0.0])

    def test_week_buckets_align_to_monday(self):
        sunday = W1 + timedelta(days=6)
        table = retention([Event("a", "app_open", sunday)], weeks=1)
        self.assertIn(W1.date().isoformat(), table)

    def test_empty(self):
        self.assertEqual(retention([]), {})


if __name__ == "__main__":
    unittest.main()
