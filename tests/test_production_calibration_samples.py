import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ex_calibrator_registry import MODEL_VERSION
from ex_history_archive import utc
from ex_production_calibration_samples import sample_progress, settled_production_samples


class ProductionCalibrationSamplesTests(unittest.TestCase):
    def test_only_sealed_production_inputs_with_verified_results_are_collected(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            cutoff = utc("2026-12-03T12:00:00Z")
            kickoff = "2026-11-29T22:00:00Z"  # Monday in TRT, current week.
            fixture = {"event_id": "1", "league": "en.1", "team_ids": {"home": "2", "away": "3"},
                       "kickoff_at": kickoff}
            daily = {"fixture": fixture, "as_of": "2026-11-29T20:00:00.100000Z",
                     "production_score_model_version": MODEL_VERSION,
                     "markets": {"markets": {"MS1": {"status": "EVIDENCE_COMPLETE_UNCALIBRATED",
                                                      "weighted_score": .61}}},
                     "domestic_research": {"baseline": {"home_win": .55}},
                     "auto_control_by_market": {"MS1": {"issues": ["odds_lock:blocked", "exg:uncalibrated"]}}}
            result = {"event_id": "1", "league": "en.1", "teams": fixture["team_ids"], "kickoff": kickoff,
                      "settled_at": "2026-11-30T00:05:00Z", "score": [2, 0],
                      "labels": {"2.5_UST": 0, "KG_VAR": 0, "MS1": 1, "MS2": 0},
                      "official_review": {"scope": "REVIEWED_OFFICIAL_RESULT",
                                          "verified_at": "2026-11-30T00:06:00Z"}}

            def pack(name, row, sealed="2026-11-29T20:10:00Z"):
                d = root / name
                (d / "forecasts").mkdir(parents=True, exist_ok=True)
                (d / "receipt.json").write_text(json.dumps({"name": "ex-prospective-forecasts-2026-11-29",
                                                           "created_at": sealed}))
                (d / "forecasts/daily-analysis.json").write_text(json.dumps([row]))

            pack("research", {**daily, "production_score_model_version": "RESEARCH"})
            pack("late", daily, kickoff)
            pack("incomplete", {**daily, "auto_control_by_market": {"MS1": {"issues": ["context:unverified"]}}})
            self.assertEqual([], settled_production_samples(root, [result], cutoff))
            pack("valid", daily)
            pack("later", daily, "2026-11-29T21:00:00Z")
            rows = settled_production_samples(root, [result], cutoff)
            self.assertEqual(1, len(rows))
            self.assertEqual(.61, rows[0]["weighted_score"])
            self.assertEqual("2026-11-29T20:00:01Z", rows[0]["predicted_at"])
            self.assertEqual("2026-11-30T00:06:00Z", rows[0]["settled_at"])
            self.assertEqual(0, sample_progress(rows, cutoff)["MS1"]["completed_trt_weeks"])
            self.assertEqual(1, sample_progress(rows, utc("2026-12-07T00:00:00Z"))["MS1"]["completed_trt_weeks"])
            self.assertEqual([], settled_production_samples(root, [{**result, "official_review": {}}], cutoff))
            self.assertEqual([], settled_production_samples(root, [result, {**result, "score": [1, 2]}], cutoff))
            alternate = {**result, "kickoff": "2026-11-29T22:00:00+00:00", "score": (2, 0),
                         "settled_at": "2026-11-30T00:04:00Z",
                         "official_review": {**result["official_review"], "verified_at": "2026-11-30T00:07:00Z"}}
            self.assertEqual(rows, settled_production_samples(root, [alternate, result], cutoff))
            late = {**alternate, "official_review": {**alternate["official_review"],
                                                      "verified_at": "2026-12-04T00:00:00Z"}}
            provisional = {**alternate, "score": [1, 2], "official_review": {}}
            premature = {**alternate, "official_review": {**alternate["official_review"], "verified_at": kickoff}}
            self.assertEqual(rows, settled_production_samples(root, [late, provisional, premature, result], cutoff))
            self.assertEqual([], settled_production_samples(root, [late, provisional, premature], cutoff))
