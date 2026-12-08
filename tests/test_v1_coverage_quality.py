import unittest

from research.v1_coverage_quality import alternatives, transfer


class CoverageQualityTests(unittest.TestCase):
    def test_redistribution_preserves_total_and_market_consistency(self):
        self.assertAlmostEqual(sum(transfer(.1, 1.0, 100)), 1.1)
        features = (((1.8, 1.1), (2.0, 1.2), (1.7, 1.2)),
                    ((1.1, 1.5), (1.0, 1.6), (1.1, 1.6)), .4)
        arms = alternatives(features, 3.4)
        for model in arms.values():
            self.assertAlmostEqual(sum(model[k] for k in ("home_win", "draw", "away_win")), 1.)
        self.assertAlmostEqual(arms["coverage_only"]["over25"], arms["league_strength_only"]["over25"])
        self.assertAlmostEqual(arms["coverage_only"]["over25"], arms["low_score_dependence"]["over25"])
        self.assertNotAlmostEqual(arms["coverage_only"]["btts"], arms["low_score_dependence"]["btts"])
