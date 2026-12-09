"""Frozen prospective short-form comparison. Never feeds production decisions."""
import hashlib
import json
import math
from collections import defaultdict
from datetime import timedelta
from statistics import mean

from ex_history_archive import atomic_write, utc
from ex_historical_features import market_labels
from ex_performance_v1 import DOMESTIC, EUROPE, KEYS, SUPPORT, intensity, score_model
from ex_research_components import metrics
from research.performance_v1_approval import completed_weeks, high_group, paired_outcomes
from run_ex_prospective_pipeline import archive_history

MODEL = "SHORT-FORM-POISSON-V1"
PROTOCOL = {
    "sample": 5, "max_history_days": 365, "max_latest_age_days": 90,
    "candidate_sources": ["SAME_DOMESTIC_LEAGUE_PER_TEAM", "UEFA_MAIN_COMPETITIONS_BOTH_TEAMS"],
    "production_eligible": False, "minimum_matched_test": 100, "minimum_completed_trt_weeks": 8,
    "decision": "Independent review required. Compare paired Brier, log-loss, calibration and >=70% realized coverage before proposing adoption.",
}


def forecast_short(facts, targets):
    by_team = defaultdict(list)
    for row in facts:
        if row["score"] is None or row["finished"] is None or row["captured_at"] is None:
            continue
        if not row["kickoff"] < row["finished"] <= row["captured_at"]:
            continue
        for side, club in row["teams"].items():
            by_team[club, side].append(row)

    for target in targets:
        cutoff = target["as_of"]
        pools = {}
        for side, club in target["teams"].items():
            pools[side] = [r for r in by_team[club, side]
                           if r["event_id"] != target["event_id"]
                           and cutoff - timedelta(days=PROTOCOL["max_history_days"]) <= r["kickoff"]
                           and r["captured_at"] < cutoff]
        domestic = {}
        for side, pool in pools.items():
            league_rows = [r for r in pool if r["competition"] in DOMESTIC or r["competition"] in SUPPORT]
            if target["competition"] not in EUROPE:
                domestic[side] = [r for r in league_rows if r["competition"] == target["competition"]]
            elif league_rows:
                latest = max(league_rows, key=lambda r: r["kickoff"])["competition"]
                domestic[side] = [r for r in league_rows if r["competition"] == latest]
        choices = [(PROTOCOL["candidate_sources"][0], domestic)]
        if target["competition"] in EUROPE:
            choices.append((PROTOCOL["candidate_sources"][1], {
                side: [r for r in pool if r["competition"] in EUROPE] for side, pool in pools.items()
            }))
        diagnostics = {}
        for scope, sides in choices:
            samples = {side: sorted(sides.get(side, []), key=lambda r: (r["kickoff"], r["event_id"]))[-5:]
                       for side in ("home", "away")}
            diagnostics[scope] = {s: len(rows) for s, rows in samples.items()}
            if any(len(rows) != 5 or cutoff - rows[-1]["kickoff"] > timedelta(days=90)
                   for rows in samples.values()):
                continue
            home, away = samples["home"], samples["away"]
            grid = score_model(intensity(mean([r["score"][0] for r in home + away])),
                               intensity(mean([r["score"][1] for r in home + away])), 0)
            yield target, {
                "scope": scope, "markets": {m: grid[k] for m, k in KEYS.items()},
                "draw": grid["draw"], "sample_counts": diagnostics,
                "sample_ids": {s: [r["event_id"] for r in rows] for s, rows in samples.items()},
            }
            break
        else:
            yield target, {"scope": "INSUFFICIENT_RECENT_FORM", "sample_counts": diagnostics}


def prior_challengers(paths):
    chosen = {}
    for path in paths:
        source = path / "short-form-challenger.json"
        if not source.is_file():
            continue
        raw = source.read_bytes()
        seal = json.loads((path / "short-form-seal.json").read_bytes())
        if hashlib.sha256(raw).hexdigest() != seal["sha256"][source.name]:
            raise ValueError(f"Short form seal does not match {source}")
        report = json.loads(raw)
        if (report["model"] != MODEL or report["protocol"] != PROTOCOL
                or report["sealed_at"] != seal["sealed_at"]):
            raise ValueError(f"Incompatible short form report {source}")
        for row in report["fixtures"]:
            if not row.get("markets") or not utc(row["observed_at"]) <= utc(row["sealed_at"]) < utc(row["kickoff_at"]):
                continue
            key = row["event_id"]
            old = chosen.get(key)
            if old and any(old[k] != row[k] for k in ("league", "teams", "kickoff_at")):
                raise ValueError(f"Conflicting short form fixture {key}")
            if old is None or row["sealed_at"] < old["sealed_at"]:
                chosen[key] = row
    return chosen


def seal_challenger(path, rows, stamp):
    raw = (json.dumps(dict(model=MODEL, protocol=PROTOCOL, sealed_at=stamp.isoformat(),
                           fixtures=rows), indent=2) + "\n").encode()
    name = "short-form-challenger.json"
    atomic_write(path / name, raw)
    atomic_write(path / "short-form-seal.json", (json.dumps({
        "sealed_at": stamp.isoformat(), "sha256": {name: hashlib.sha256(raw).hexdigest()}
    }, indent=2) + "\n").encode())


def evaluate_challenger(rows, settlements, as_of):
    verified, conflicts = {}, set()
    archive_history(settlements, [], as_of, verified_outcomes=verified, conflicts=conflicts)
    predictions = {}
    lookup = {r["event_id"]: r for r in rows if r.get("markets")}
    for event, r in lookup.items():
        if event not in conflicts:
            for market, value in r["markets"].items():
                predictions[event, market] = dict(fixture_id=event, market=market, competition=r["league"],
                    teams=r["teams"], kickoff_at=r["kickoff_at"], sealed_at=r["sealed_at"], weighted_score=value)
    records = paired_outcomes(predictions, verified, as_of)

    def measure(block, values):
        if not block:
            return None
        labels = [{"label": r["outcome"]} for r in block]
        summary, _ = metrics(labels, values)
        loss = [-math.log(max(1e-15, p if r["outcome"] else 1 - p))
                for r, p in zip(block, values, strict=True)]
        return {**summary, "examples": len(block), "log_loss": mean(loss),
                "high_coverage": sum(p >= .70 for p in values) / len(block),
                "high": high_group([dict(outcome=r["outcome"], probability=p)
                                    for r, p in zip(block, values, strict=True)])}

    report = {}
    for market in KEYS:
        valid = [r for r in records if r["market"] == market]
        pairs = {}
        for name in ("current_model", "league_reference"):
            block = [r for r in valid if market in (lookup[r["fixture_id"]].get(name) or {})]
            pairs[name] = dict(examples=len(block), completed_trt_weeks=completed_weeks(block, as_of),
                               candidate=measure(block, [r["weighted_score"] for r in block]),
                               reference=measure(block, [lookup[r["fixture_id"]][name][market] for r in block]))
        extra = [r for r in valid if not lookup[r["fixture_id"]].get("current_model")]
        report[market] = dict(paired=pairs, candidate=measure(valid, [r["weighted_score"] for r in valid]),
                              extra_coverage=measure(extra, [r["weighted_score"] for r in extra]))
    return dict(status="RESEARCH_ONLY", cumulative_fixtures=len(lookup), markets=report)
