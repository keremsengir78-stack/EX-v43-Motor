"""Settle pre-match sealed V1 challenger comparisons using verified result packs."""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from ex_daily_official import league_reviews
from ex_history_archive import HistoryArchive, atomic_write, paced_download, utc
from ex_historical_features import market_labels
from ex_leagues import APPROVED_LEAGUES
from ex_retrospective import observed_season
from research.run_v1_coverage_quality import assess, digest, sealed_daily
from run_ex_prospective_pipeline import archive_history, jsonl, settle

CHALLENGERS = {
    "2.5_UST": "goal_environment",
    "MS1": "league_and_opponent_strength",
}


def read_events(packs, now):
    events = {}
    for pack in packs:
        report, _ = sealed_daily(pack)
        if report["scope"] != "RESEARCH_ONLY_NON_PRODUCTION":
            raise ValueError(f"Unexpected comparison scope: {pack}")
        targets = {r["event_id"]: r for r in report["target_source"]}
        for row in report["prospective_research_forecasts"]:
            event = row["event"]
            target = targets[event]
            kickoff = utc(row["kickoff_utc"])
            seal = utc(row["sealed_at"])
            if not utc(row["input_cutoff"]) < seal < kickoff or kickoff != utc(target["kickoff"]):
                raise ValueError(f"Invalid pre-match timestamp or identity: {event}")
            if seal > now:
                raise ValueError(f"Future comparison seal: {event}")
            previous = events.get(event)
            if previous and previous != (row, target):
                raise ValueError(f"Conflicting comparison forecasts for {event}")
            events[event] = row, target

    return events


def evaluate(events, verified, now):
    cohorts = defaultdict(list)
    status = []
    for event, (row, target) in sorted(events.items()):
        league = target["league"]
        kickoff = utc(row["kickoff_utc"])
        entry = verified.get(event)
        reason = "AWAITING_KICKOFF" if now < kickoff else "AWAITING_VERIFIED_RESULT"
        if entry is not None:
            available, result, _ = entry
            if (result["league"] != league or result["teams"] != target["teams"]
                    or utc(result["kickoff"]) != kickoff
                    or not kickoff < utc(result["settled_at"]) <= available < now):
                reason = "RESULT_IDENTITY_OR_TIMING_MISMATCH"
            else:
                reason = "VERIFIED_RESULT"
                labels = market_labels(*result["score"])
                for market, arm in CHALLENGERS.items():
                    candidate = row["research_arms"].get(arm)
                    if candidate is not None:
                        cohorts[league, market].append({
                            "event": event, "labels": labels, "arms": {
                                "v1": row["v1"], "candidate": candidate,
                            },
                        })
        status.append({"event": event, "league": league, "kickoff_utc": row["kickoff_utc"], "status": reason})

    results = {}
    for league in sorted({target["league"] for _, target in events.values()}):
        results[league] = {}
        for market, arm in CHALLENGERS.items():
            rows = cohorts[league, market]
            paired = [row for row in rows if row["arms"]["v1"] is not None]
            additional = [row for row in rows if row["arms"]["v1"] is None]
            results[league][market] = {
                "candidate_arm": arm,
                "paired_events": [row["event"] for row in paired],
                "new_coverage_events": [row["event"] for row in additional],
                "v1": assess(paired, market, "v1"),
                "candidate": assess(paired, market, "candidate"),
                "new_coverage_candidate": assess(additional, market, "candidate"),
            }
    return {"scope": "RESEARCH_ONLY_NON_PRODUCTION", "cutoff_utc": now.isoformat(),
            "fixtures": status, "results": results}


def collect_due(events, verified, conflicts, root, now):
    due = []
    for event, (row, target) in events.items():
        kickoff = utc(row["kickoff_utc"])
        if event in verified or event in conflicts or now < kickoff + timedelta(minutes=90):
            continue
        league = target["league"]
        season, _ = observed_season(APPROVED_LEAGUES[league][1], kickoff, None)
        due.append({
            "event_id": event, "kind": "PREMATCH_TRACKED_FIXTURE",
            "kickoff": kickoff.isoformat(), "forecast_at": row["sealed_at"],
            "sealed_at": row["sealed_at"], "league": league, "season": season,
            "names": row["names"], "teams": target["teams"],
        })
    if not due:
        return {"due": 0, "accepted": 0, "provisional": [], "pending": [], "source_errors": []}

    pack = root / "comparison-results"
    cache = pack / "settlement-cache"
    fetch = paced_download(.75)
    reviews, errors = league_reviews(due, HistoryArchive(cache, 32, fetch=fetch))
    accepted, provisional, pending = settle(
        due, HistoryArchive(cache, len(due), fetch=fetch), None, reviews,
        expected_kind="PREMATCH_TRACKED_FIXTURE")
    if accepted:
        atomic_write(pack / "settlement/tracked-verified-outcomes.jsonl", jsonl(accepted))
        receipt = {"kind": "LOCAL_VERIFIED_RESEARCH_SETTLEMENT",
                   "created_at": datetime.now(timezone.utc).isoformat()}
        atomic_write(pack / "receipt.json", (json.dumps(receipt) + "\n").encode())
    return {"due": len(due), "accepted": len(accepted), "provisional": provisional,
            "pending": pending, "source_errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packs", nargs="+", type=Path)
    parser.add_argument("--settlement-packs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--collect-official", action="store_true")
    args = parser.parse_args()
    if not args.settlement_packs.is_dir():
        parser.error("Settlement pack directory is missing")
    if args.output.exists():
        parser.error("Use a new output directory")
    now = datetime.now(timezone.utc)
    events = read_events(args.packs, now)
    verified, conflicts = {}, set()
    archive_history(args.settlement_packs, [], now, verified_outcomes=verified, conflicts=conflicts)
    args.output.mkdir(parents=True, exist_ok=False)
    collection = None
    if args.collect_official:
        collection = collect_due(events, verified, conflicts, args.output, now)
        now = datetime.now(timezone.utc)
        archive_history(args.output, [], now, verified_outcomes=verified, conflicts=conflicts)
    report = evaluate(events, verified, now)
    if collection is not None:
        report["result_collection"] = collection
    raw = (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode()
    atomic_write(args.output / "report.json", raw)
    atomic_write(args.output / "seal.json",
                 (json.dumps({"sha256": {"report.json": digest(raw)}}, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
