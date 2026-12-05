import unittest

from ex_performance_v1 import KEYS
from research.v1_probability_performance import evaluate


class ProbabilityPerformanceTests(unittest.TestCase):
    def test_research_without_prices_deduplicates_and_excludes_missing_results(self):
        match = {"event":"1","league":"de.2","teams":{"home":"7","away":"8"},
                 "kickoff_at":"2026-11-27T19:00:00Z"}
        forecast = {"probabilities":dict.fromkeys(KEYS,.8),"original_league_reference":None}
        r = evaluate([match,match,{**match,"event":"2"}], {"1":forecast,"2":forecast}, {"1":(3,0)})
        self.assertEqual(1,r["markets"]["MS1"]["n"])
        self.assertAlmostEqual(.04,r["markets"]["MS1"]["brier"])
        self.assertEqual(1,r["markets"]["MS1"]["over_70_realized"])
        self.assertEqual(1,r["markets"]["MS2"]["over_70_verified"])
        self.assertEqual(0,r["markets"]["MS2"]["over_70_realized"])
        self.assertEqual(0,r["markets"]["MS1"]["sealed_league_reference_pairs"])
