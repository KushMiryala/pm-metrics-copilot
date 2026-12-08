import unittest
from datetime import datetime, timedelta

from pmcopilot.events import Event
from pmcopilot.funnel import funnel

T = datetime(2026, 9, 7, 9, 0, 0)


def ev(user, event, hours=0):
    return Event(user, event, T + timedelta(hours=hours))


class FunnelTests(unittest.TestCase):
    def test_counts_users_reaching_each_step(self):
        events = [
            ev("a", "signup"), ev("a", "activate", 1), ev("a", "purchase", 2),
            ev("b", "signup"), ev("b", "activate", 1),
            ev("c", "signup"),
        ]
        rows = funnel(events, ["signup", "activate", "purchase"])
        self.assertEqual([r["users"] for r in rows], [3, 2, 1])
        self.assertEqual(rows[2]["from_top"], round(1 / 3, 4))
        self.assertEqual(rows[1]["from_prev"], round(2 / 3, 4))

    def test_out_of_order_events_do_not_count(self):
        events = [ev("a", "purchase"), ev("a", "signup", 1), ev("a", "activate", 2)]
        rows = funnel(events, ["signup", "activate", "purchase"])
        self.assertEqual([r["users"] for r in rows], [1, 1, 0])

    def test_unrelated_events_ignored(self):
        events = [ev("a", "signup"), ev("a", "app_open", 1), ev("a", "activate", 2)]
        rows = funnel(events, ["signup", "activate"])
        self.assertEqual([r["users"] for r in rows], [1, 1])

    def test_empty(self):
        self.assertEqual(funnel([], ["signup"]), [{"step": "signup", "users": 0, "from_top": 0.0, "from_prev": 1.0}])


if __name__ == "__main__":
    unittest.main()
