import unittest

from pmcopilot.narrative import recommend_funnel, recommend_retention

ROWS = [
    {"step": "signup", "users": 100, "from_top": 1.0, "from_prev": 1.0},
    {"step": "activate", "users": 40, "from_top": 0.4, "from_prev": 0.4},
    {"step": "purchase", "users": 5, "from_top": 0.05, "from_prev": 0.125},
]
READOUT = "Funnel: 100 users entered, 5 finished (5.0% overall conversion). Biggest drop-off is at 'purchase'."


class NarrativeTests(unittest.TestCase):
    def test_funnel_prompt_carries_verified_numbers(self):
        seen = []

        def spy(prompt):
            seen.append(prompt)
            return "recommendations here"

        out = recommend_funnel(spy, ROWS, READOUT)
        self.assertEqual(out, "recommendations here")
        self.assertEqual(len(seen), 1)
        self.assertIn(READOUT, seen[0])
        self.assertIn("activate: 40 users (40.0% of top", seen[0])
        self.assertIn("do not change these numbers", seen[0])

    def test_retention_prompt_carries_readout(self):
        seen = []
        recommend_retention(lambda p: seen.append(p) or "ok", "Week-1 retention is improving.")
        self.assertIn("Week-1 retention is improving.", seen[0])
        self.assertIn("do not change these numbers", seen[0])


if __name__ == "__main__":
    unittest.main()
