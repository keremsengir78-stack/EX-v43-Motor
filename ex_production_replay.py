"""Replay an accepted market's weighted production score from sealed JSON inputs."""

import json
import math

from ex_auto_control import MARKET_KEYS, snapshot
from ex_calibrator_registry import MODEL_VERSION
from ex_decision import WEIGHTS, weighted_evidence


def seal_production_inputs(fixture, as_of, evidence, probabilities, first):
    payload = {
        "fixture": {key: fixture.get(key) for key in ("event_id", "league", "team_ids", "kickoff_at")},
        "as_of": as_of,
        "model_version": MODEL_VERSION,
        "weights": WEIGHTS,
        "components": evidence,
        "market_baselines_pct": probabilities,
    }
    try:
        saved = json.loads(json.dumps(payload, allow_nan=False))
        seal = {"inputs": saved, "sha256": snapshot(saved)}
    except (ValueError, TypeError, OverflowError):
        return {"status": "BLOCKED", "issue": "tur2:invalid_production_snapshot"}
    return {**seal, **replay_production_score(seal, first)}


def replay_production_score(seal, first):
    """Check integrity and reproduce the score without retrieving evidence."""
    try:
        payload = seal["inputs"]
        if snapshot(payload) != seal["sha256"]:
            return {"status": "BLOCKED", "issue": "tur2:production_snapshot_mismatch"}
        if payload["model_version"] != MODEL_VERSION or payload["weights"] != WEIGHTS:
            return {"status": "BLOCKED", "issue": "tur2:production_model_mismatch"}
        original = payload["market_baselines_pct"]
        if not all(type(original[key]) in (int, float) and math.isfinite(original[key])
                   and 0 <= original[key] <= 100 for key in MARKET_KEYS):
            return {"status": "BLOCKED", "issue": "tur2:invalid_market_probabilities"}
        total = sum(original[key] for key in ("MS1", "MSX", "MS2"))
        replayed = {
            market: weighted_evidence(components, payload["as_of"])
            for market, components in payload["components"].items()
        }
        markets = {}
        for market, score in replayed.items():
            fields = ("status", "weighted_score", "contributions")
            consistent = all(first[market][key] == score[key] for key in fields)
            markets[market] = {"score": score["weighted_score"], "contributions": score["contributions"],
                               "status": "PASSED" if consistent and score["weighted_score"] is not None else "BLOCKED"}
        total_valid = abs(total - 100) <= .1
        return {"status": "PASSED" if total_valid and all(r["status"] == "PASSED" for r in markets.values())
                else "BLOCKED", "result_probability_sum_pct": total, "result_probability_sum_valid": total_valid,
                "markets": markets}
    except (ValueError, TypeError, KeyError, OverflowError):
        return {"status": "BLOCKED", "issue": "tur2:invalid_production_snapshot"}
