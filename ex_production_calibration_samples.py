"""Collect settled production-score samples without fitting or approving a calibrator."""

import datetime as dt
import json
from zoneinfo import ZoneInfo

from ex_calibrator_registry import MODEL_VERSION, probability
from ex_evidence_store import artifact_base_name
from ex_history_archive import utc
from ex_historical_features import market_labels
from ex_leagues import APPROVED_LEAGUES
from ex_decision import MARKETS

TRT = ZoneInfo("Europe/Istanbul")


def whole_second(stamp):
    """Round availability forward for the calibrator's canonical UTC fields."""
    return stamp.replace(microsecond=0) + dt.timedelta(seconds=bool(stamp.microsecond))


def production_score_status(score, gate):
    """Expose the pre-calibration score only after all non-price evidence gates pass."""
    blockers = gate.get("issues")
    valid = (
        score.get("status") == "EVIDENCE_COMPLETE_UNCALIBRATED"
        and probability(score.get("weighted_score"))
        and isinstance(blockers, list)
        and all(isinstance(issue, str) and (issue.startswith("odds_lock:") or issue in
                {"exg:uncalibrated", "exg:below_70_percent"}) for issue in blockers)
    )
    return {
        "status": "ELIGIBLE_PRECALIBRATION" if valid else "BLOCKED",
        "weighted_score": score["weighted_score"] if valid else None,
    }


def settled_production_samples(packs, outcomes, as_of):
    """Join the earliest eligible sealed daily score to an officially reviewed result."""
    results, conflicted = {}, set()
    for result in outcomes:
        event = result["event_id"]
        review = result.get("official_review") or {}
        if review.get("scope") != "REVIEWED_OFFICIAL_RESULT" or not review.get("verified_at"):
            continue
        kickoff = utc(result["kickoff"])
        settled = utc(result["settled_at"])
        reviewed = utc(review["verified_at"])
        if not kickoff < min(settled, reviewed) <= max(settled, reviewed) < as_of:
            continue
        available = max(settled, reviewed)
        identity = result["league"], result["teams"], kickoff, tuple(result["score"])
        previous = results.get(event)
        if previous and previous[0] != identity:
            conflicted.add(event)
        if previous is None or available < previous[1]:
            results[event] = identity, available, result

    samples = {}
    for receipt in sorted(packs.glob("*/receipt.json")):
        meta = json.loads(receipt.read_bytes())
        if artifact_base_name(meta.get("name")) != "ex-prospective-forecasts":
            continue
        sealed = utc(meta["created_at"])
        paths = [p for p in (receipt.parent / "forecasts/daily-analysis.json",
                             receipt.parent / "daily-analysis.json") if p.is_file()]
        if len(paths) != 1 or sealed >= as_of:
            continue
        for daily in json.loads(paths[0].read_bytes()):
            fixture = daily["fixture"]
            event = fixture["event_id"]
            entry = results.get(event)
            if (event in conflicted or not entry or fixture["league"] not in APPROVED_LEAGUES
                    or daily.get("production_score_model_version") != MODEL_VERSION):
                continue
            identity, measured_at, result = entry
            kickoff = utc(fixture["kickoff_at"])
            predicted = utc(daily["as_of"])
            if ((fixture["league"], fixture["team_ids"], kickoff) != identity[:3]
                    or not predicted <= sealed < kickoff):
                continue
            predicted_second, settled_second = whole_second(predicted), whole_second(measured_at)
            if kickoff.microsecond or not predicted_second < kickoff < settled_second < as_of:
                continue
            labels = market_labels(*result["score"])
            if labels != result["labels"]:
                continue
            baseline = (daily.get("domestic_research") or {}).get("baseline") or {}
            for market, name in zip(MARKETS, ("over25", "btts", "home_win", "away_win"), strict=True):
                score = daily.get("markets", {}).get("markets", {}).get(market, {})
                gate = daily.get("auto_control_by_market", {}).get(market, {})
                production = production_score_status(score, gate)
                if production["status"] != "ELIGIBLE_PRECALIBRATION" or not probability(baseline.get(name)):
                    continue
                row = {"fixture_id": event, "market": market, "competition": fixture["league"],
                       "model_version": MODEL_VERSION, "weighted_score": score["weighted_score"],
                       "reference_probability": baseline[name], "outcome": labels[market],
                       "predicted_at": predicted_second.strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "sealed_at": sealed.isoformat(), "kickoff_at": kickoff.strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "settled_at": settled_second.strftime("%Y-%m-%dT%H:%M:%SZ")}
                key = event, market
                previous = samples.get(key)
                if previous is None or sealed < utc(previous["sealed_at"]):
                    samples[key] = row
                elif sealed == utc(previous["sealed_at"]) and previous != row:
                    raise ValueError("Conflicting production scores sealed at the same instant")
    return sorted(samples.values(), key=lambda row: (row["kickoff_at"], row["fixture_id"], row["market"]))


def sample_progress(samples, as_of):
    current = as_of.astimezone(TRT).date()
    monday = current - dt.timedelta(days=current.weekday())
    report = {}
    for market in MARKETS:
        rows = [row for row in samples if row["market"] == market]
        weeks = {day.isocalendar()[:2] for row in rows
                 if (day := utc(row["kickoff_at"]).astimezone(TRT).date()) < monday}
        report[market] = {"eligible_samples": len(rows), "completed_trt_weeks": len(weeks),
                          "minimum_sample_gap": max(0, 100 - len(rows)),
                          "minimum_week_gap": max(0, 8 - len(weeks))}
    return report
