import unittest

from pmcopilot.insights import funnel_readout, retention_readout


class InsightTests(unittest.TestCase):
    def test_funnel_readout_names_biggest_drop(self):
        rows = [
            {"step": "signup", "users": 100, "from_top": 1.0, "from_prev": 1.0},
            {"step": "activate", "users": 80, "from_top": 0.8, "from_prev": 0.8},
            {"step": "purchase", "users": 10, "from_top": 0.1, "from_prev": 0.125},
        ]
        text = funnel_readout(rows, ["signup", "activate", "purchase"])
        self.assertIn("purchase", text)
        self.assertIn("10.0%", text)

    def test_retention_readout_reports_trend(self):
        table = {
            "2026-09-07": {"size": 10, "retention": [1.0, 0.4]},
            "2026-09-14": {"size": 10, "retention": [1.0, 0.6]},
        }
        text = retention_readout(table)
        self.assertIn("improving", text)
        self.assertIn("60.0%", text)

    def test_empty_inputs(self):
        self.assertIn("No funnel", funnel_readout([], ["a"]))
        self.assertIn("No retention", retention_readout({}))


if __name__ == "__main__":
    unittest.main()
