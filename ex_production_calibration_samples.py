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


def settled_production_samples(packs, outcomes, as_of):
    """Join the earliest eligible sealed daily score to an officially reviewed result."""
    results, conflicted = {}, set()
    for result in outcomes:
        event = result["event_id"]
        previous = results.get(event)
        fields = ("league", "teams", "kickoff", "score")
        if previous and any(previous[k] != result[k] for k in fields):
            conflicted.add(event)
        if previous is None or utc(result["settled_at"]) < utc(previous["settled_at"]):
            results[event] = result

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
            result = results.get(event)
            if (event in conflicted or not result or fixture["league"] not in APPROVED_LEAGUES
                    or daily.get("production_score_model_version") != MODEL_VERSION
                    or result.get("official_review", {}).get("scope") != "REVIEWED_OFFICIAL_RESULT"):
                continue
            kickoff = utc(fixture["kickoff_at"])
            predicted, settled = utc(daily["as_of"]), utc(result["settled_at"])
            if ((fixture["league"], fixture["team_ids"], kickoff) !=
                    (result["league"], result["teams"], utc(result["kickoff"]))
                    or not predicted <= sealed < kickoff < settled < as_of):
                continue
            measured_at = max(settled, utc(result["official_review"]["verified_at"]))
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
                blockers = gate.get("issues")
                if (score.get("status") != "EVIDENCE_COMPLETE_UNCALIBRATED"
                        or not probability(score.get("weighted_score")) or not probability(baseline.get(name))
                        or not isinstance(blockers, list)
                        or any(not isinstance(x, str) or (not x.startswith("odds_lock:") and x not in
                               {"exg:uncalibrated", "exg:below_70_percent"}) for x in blockers)):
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
