"""Synthetic acceptance only. No production registration is installed."""
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ex_calibrator_registry import MODEL_VERSION, mapping, validate_registration
from ex_daily_research import daily_analysis
from ex_decision import MARKETS
from ex_history_archive import HistoryArchive, utc
from ex_production_calibration_samples import sample_progress, settled_production_samples
from ex_production_replay import replay_production_score
from run_ex_prospective_pipeline import settle
from ex_out_of_sample_audit import audit_out_of_sample


def registration():
    def rows(n, start, prefix):
        for index in range(n):
            day = (start + timedelta(days=index)).isoformat()
            score = 1 if index % 2 else 0
            yield {"fixture_id": f"{prefix}-{index}", "market": "MS1", "competition": "UEL",
                   "predicted_at": day + "T09:00:00Z", "kickoff_at": day + "T19:00:00Z",
                   "settled_at": day + "T21:00:00Z", "outcome": score, "weighted_score": score,
                   "probability": mapping(score, -4, 8), "reference_probability": .6}

    start = "2026-06-01T00:00:00Z"
    approved = "2026-10-01T00:00:00Z"
    records = [*rows(30, date(2026, 3, 1), "training"), *rows(100, date(2026, 6, 1), "held-out")]
    return {"id": "controlled-Ms1-only", "model_version": MODEL_VERSION, "market": "MS1",
            "competitions": ["UEL"], "coefficients": (-4, 8), "frozen_at": start, "approved_at": approved,
            "independent_review": "https://example.org/synthetic-review",
            "holdout": audit_out_of_sample(records, "MS1", start, approved)}


class ProductionFinalTests(unittest.TestCase):
    def test_rejects_unreviewed_version_scope_and_unmatched_mapping(self):
        entry = registration()
        self.assertTrue(validate_registration(entry, "MS1"))
        for changes in ({"model_version": "wrong"}, {"coefficients": (0, 1)},
                        {"competitions": ["UCL"]}, {"independent_review": ""}):
            self.assertFalse(validate_registration({**entry, **changes}, "MS1"))
        altered = deepcopy(entry)
        altered["holdout"]["split"]["test"][0]["reference_probability"] = True
        self.assertFalse(validate_registration(altered, "MS1"))

    def test_real_daily_decision_path_passes_and_blocks_by_gate(self):
        cutoff = utc("2026-11-26T09:00:00Z")
        kickoff = utc("2026-11-26T20:00:00Z")
        stamp = "2026-11-26T08:50:00Z"
        url = "https://site.api.espn.com/test"
        board = {"url": url, "retrieved_at": stamp}
        fixture = {"league": "UEL", "event_id": "controlled", "home": "Alpha", "away": "Beta",
                   "team_ids": {"home": "1001", "away": "1002"}, "date": "2026-11-26",
                   "kickoff_at": kickoff.isoformat(), "fixture_source": url, "fixture_checked_at": stamp}
        common = {"fixture": fixture, "accepted_at": "2026-11-26T08:55:00Z"}
        parts = {name: {"verified": True, "score": .9, "source": "controlled", "timestamp": stamp}
                 for name in ("team_strength", "match_conditions", "external_factors")}
        params = {"board_evidence": board,
                  "cup_evidence": ({(kickoff, "alpha", "beta")}, {"retrieved_at": stamp}),
                  "context_review": {**common, "status": "CONTEXT_CROSS_VERIFIED"},
                  "ingestion_review": {**common, "status": "INGESTED_CROSS_VERIFIED",
                                       "independent_sources_confirmed": 2},
                  "component_review": {**common, "status": "COMPONENTS_CROSS_VERIFIED",
                                       "markets": {"MS1": parts}}}
        quote = {"market": "MS1", "decimal_odds": 1.20, "bookmaker": "Controlled",
                 "observed_at": stamp, "source": "Controlled price"}
        history = {}
        for side, club, league in (("home", "1001", "eng.1"), ("away", "1002", "ita.1")):
            history[club] = []
            for year in (2025, 2026):
                for day in range(1, 11):
                    when = utc(f"{year}-09-{day:02}T10:00:00Z")
                    history[club].append({"kickoff": when, "finished": when + timedelta(hours=2),
                                          "captured_at": when + timedelta(hours=3), "competition": league,
                                          "teams": {side: club, "away" if side == "home" else "home": "other"},
                                          "score": (2, 1)})

        def run(**changes):
            inputs = {**params, "quotes": [quote], "by_team": history, **changes}
            return daily_analysis(fixture, None, None, cutoff, **inputs)

        # Start from the actual daily decision, then settle the sealed sample through
        # the same raw-summary and official-review checks as a regular result run.
        calibration_parts = {feature: {**parts[feature], "score": value}
                             for feature, value in zip(parts, (.8, .6, .4), strict=True)}
        with patch.dict("ex_decision._APPROVED_CALIBRATORS", {}, clear=True):
            daily = run(quotes=[], component_review={**params["component_review"],
                                                     "markets": dict.fromkeys(MARKETS, calibration_parts)})
        partial = run(quotes=[], component_review={**params["component_review"],
                      "markets": {"MS1": {"team_strength": calibration_parts["team_strength"]}}})
        review = partial["production_evidence_status"]["component_admission"]["MS1"]
        self.assertEqual("ACCEPTED", review["team_strength"]["status"])
        self.assertEqual(.4, review["team_strength"]["accepted_weighted_contribution"])
        self.assertEqual("EVIDENCE_REJECTED", review["match_conditions"]["status"])
        self.assertEqual(["match_conditions:missing"], review["match_conditions"]["issues"])
        self.assertIsNone(partial["markets"]["markets"]["MS1"]["weighted_score"])
        self.assertEqual("BLOCKED", partial["production_scores"]["MS1"]["status"])
        self.assertFalse(partial["ex_final_allowed"])

        for market in MARKETS:
            score = daily["markets"]["markets"][market]
            self.assertEqual(.66, score["weighted_score"])
            self.assertEqual({"status": "ELIGIBLE_PRECALIBRATION", "weighted_score": .66},
                             daily["production_scores"][market])
            self.assertIsNone(score["ex_g"]["probability"])
            self.assertIn("exg:uncalibrated", daily["auto_control_by_market"][market]["issues"])
        self.assertEqual([], daily["final_markets"])
        replay = daily["production_replay"]
        self.assertEqual("PASSED", replay["status"])
        self.assertEqual({market: .66 for market in MARKETS},
                         {market: check["score"] for market, check in replay["markets"].items()})
        self.assertLessEqual(abs(100 - replay["result_probability_sum_pct"]), .1)
        self.assertEqual("PASSED", replay_production_score(json.loads(json.dumps(replay)),
                                                          daily["markets"]["markets"])["status"])
        modified = deepcopy(replay)
        modified["inputs"]["components"]["MS1"]["team_strength"]["score"] = .3
        self.assertEqual("tur2:production_snapshot_mismatch",
                         replay_production_score(modified, daily["markets"]["markets"])["issue"])

        with TemporaryDirectory() as temp:
            root = Path(temp)
            pack = root / "packs/1"
            pack.mkdir(parents=True)
            sealed, completed = cutoff + timedelta(minutes=1), kickoff + timedelta(hours=2)
            (pack / "receipt.json").write_text(json.dumps({"name": "ex-prospective-forecasts",
                                                           "created_at": sealed.isoformat()}))
            (pack / "daily-analysis.json").write_text(json.dumps([daily]))
            target = {"event_id": fixture["event_id"], "league": fixture["league"], "season": 2026,
                      "teams": fixture["team_ids"], "names": {"home": fixture["home"], "away": fixture["away"]},
                      "kickoff": fixture["kickoff_at"], "forecast_at": cutoff.isoformat(),
                      "kind": "PROSPECTIVE_VENUE5_RESEARCH"}
            competitors = [{"homeAway": side, "team": {"id": club}, "score": goals}
                           for (side, club), goals in zip(fixture["team_ids"].items(), (2, 1), strict=True)]
            match = {"id": fixture["event_id"], "date": fixture["kickoff_at"], "competitors": competitors,
                     "status": {"type": {"state": "post", "name": "STATUS_FULL_TIME", "completed": True}}}
            raw = json.dumps({"header": {"id": fixture["event_id"], "competitions": [match]}}).encode()
            official = {"league": "UEL", "date": fixture["date"], "home": fixture["home"], "away": fixture["away"],
                        "source": "https://www.uefa.com/synthetic-result", "scope": "REVIEWED_OFFICIAL_RESULT",
                        "verified_at": completed.isoformat(), "score": [2, 1]}
            archive = HistoryArchive(root / "raw-results", 1, fetch=lambda _: raw, clock=lambda: completed)
            results, provisional, pending = settle([target], archive, sealed, [official])
            self.assertEqual((1, [], []), (len(results), provisional, pending))
            audit_at = completed + timedelta(days=8)
            samples = settled_production_samples(root / "packs", results, audit_at)
            self.assertEqual(set(MARKETS), {r["market"] for r in samples})
            self.assertEqual({.66}, {r["weighted_score"] for r in samples})
            self.assertEqual({"2.5_UST": 1, "KG_VAR": 1, "MS1": 1, "MS2": 0},
                             {r["market"]: r["outcome"] for r in samples})
            self.assertTrue(all(v["eligible_samples"] == v["completed_trt_weeks"] == 1
                                for v in sample_progress(samples, audit_at).values()))
        with patch.dict("ex_decision._APPROVED_CALIBRATORS", {"MS1": registration()}, clear=True):
            self.assertEqual(["MS1"], run()["final_markets"])
            exact_probability = {"status": "EX_G_AVAILABLE", "market": "MS1", "probability": .8}
            for price, expected in ((1.24, "BLOCKED"), (1.25, "BLOCKED"), (1.26, "FINAL")):
                with self.subTest(price=price), patch(
                        "ex_auto_control.ex_g_from_evidence", side_effect=lambda market, *_args, **_kwargs:
                        exact_probability if market == "MS1" else {"status": "EX_G_UNAVAILABLE"}):
                    result = run(quotes=[{**quote, "decimal_odds": price}])["auto_control_by_market"]["MS1"]
                    self.assertEqual(expected, result["status"])
                    self.assertEqual(.8 - 1 / price, result["ex_d"])
                    self.assertEqual(expected == "BLOCKED", "odds_lock:non_positive_ex_d" in result["issues"])
            early_quote = {**quote, "observed_at": (kickoff - timedelta(hours=49)).isoformat()}
            self.assertIn("odds_lock:blocked",
                          run(quotes=[early_quote])["auto_control_by_market"]["MS1"]["issues"])
            early = kickoff - timedelta(hours=60)
            early_stamp = (early - timedelta(minutes=10)).isoformat()
            early_fixture = {**fixture, "fixture_checked_at": early_stamp}
            early_inputs = {
                **params,
                "board_evidence": {**board, "retrieved_at": early_stamp},
                "cup_evidence": ({(kickoff, "alpha", "beta")}, {"retrieved_at": early_stamp}),
            }
            for review in ("context_review", "ingestion_review", "component_review"):
                early_inputs[review] = {**params[review], "fixture": early_fixture,
                                        "accepted_at": (early - timedelta(minutes=5)).isoformat()}
            research = daily_analysis(early_fixture, None, None, early, by_team=history,
                                      quotes=[{**quote, "observed_at": early_stamp}], **early_inputs)
            self.assertIsNotNone(research["domestic_research"]["baseline"])
            self.assertTrue(research["tur2"])
            self.assertFalse(research["live_evidence_window"])
            self.assertIn("live_evidence:48h_pending", research["auto_control_by_market"]["MS1"]["issues"])
            self.assertIsNone(research["markets"]["markets"]["MS1"]["ex_g"]["probability"])
            self.assertEqual([], research["final_markets"])

            for changes, reason in (({"by_team": {}}, "historical_samples:incomplete"),
                                    ({"cup_evidence": None}, "second_source:unverified"),
                                    ({"context_review": None}, "context:unverified")):
                result = run(**changes)["auto_control_by_market"]["MS1"]
                self.assertEqual("BLOCKED", result["status"])
                self.assertIn(reason, result["issues"])
            with patch("ex_daily_research.cross_league_baseline",
                       side_effect=[{"baseline": None}, {"baseline": None, "other": 1}]):
                self.assertIn("tur2:recompute_mismatch", run()["auto_control_by_market"]["MS1"]["issues"])
            self.assertEqual("PASS", run(quotes=[{**quote, "decimal_odds": 1.19}])["auto_control_by_market"]["MS1"]["status"])
