"""Settle sealed calibration research arms with official normal-time results."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from ex_history_archive import atomic_write, utc
from ex_historical_features import market_labels
from research.prematch_evidence_review import sealed_file
from research.settle_v1_forward_comparison import collect_due
from run_ex_prospective_pipeline import archive_history


def read_arms(paths, cutoff):
    matches, estimates = {}, {}
    for path in paths:
        report = sealed_file(path, "report.json")
        forecasts = sealed_file(path, "forward.json")
        seal = utc(json.loads((path / "seal.json").read_bytes())["sealed_at"])
        if report["scope"] != "RESEARCH_ONLY" or not utc(report["cutoff"]) <= seal < cutoff:
            raise ValueError("Invalid research seal or cutoff")
        for row in forecasts:
            event, kickoff = row["fixture_id"], utc(row["kickoff_at"])
            if not utc(row["sealed_at"]) <= utc(report["cutoff"]) <= seal < kickoff:
                raise ValueError(f"Invalid pre-match evidence time for {event}")
            names = row.get("names") or row["teams_display"]
            target = {"league": row["competition"], "teams": row["teams"]}
            candidate = ({"kickoff_utc": kickoff.isoformat(), "sealed_at": seal.isoformat(),
                          "names": names}, target)
            previous = matches.get(event)
            if previous and (previous[1] != target or previous[0]["kickoff_utc"] != kickoff.isoformat()):
                raise ValueError(f"Fixture identity conflict for {event}")
            if previous is None or seal < utc(previous[0]["sealed_at"]):
                matches[event] = candidate
            for method, scores in row["scores"].items():
                markets = ({row["market"]: scores} if "market" in row else scores)
                if "MSX" in markets and not math.isclose(
                        sum(scores[m]["probability"] for m in ("MS1", "MSX", "MS2")), 1., abs_tol=1e-12):
                    raise ValueError(f"Invalid result distribution for {event}")
                for market, score in markets.items():
                    p = score["probability"]
                    if type(p) not in (float, int) or not 0 <= p <= 1:
                        raise ValueError(f"Invalid forecast for {event}")
                    quote = row.get("quote") if "market" in row else row["quotes"].get(market)
                    key = event, market, method
                    if key not in estimates or seal < estimates[key][0]:
                        estimates[key] = seal, p, quote
                    elif seal == estimates[key][0] and estimates[key] != (seal, p, quote):
                        raise ValueError(f"Conflicting research forecasts for {event}")
    return matches, estimates


def evaluate(matches, estimates, verified, conflicts, cutoff):
    outcomes, statuses = {}, {}
    for event, (row, target) in sorted(matches.items()):
        kickoff = utc(row["kickoff_utc"])
        entry = verified.get(event)
        reason = "AWAITING_KICKOFF" if kickoff > cutoff else "AWAITING_VERIFIED_RESULT"
        if event in conflicts:
            reason = "RESULT_CONFLICT"
        elif entry:
            received, result, _ = entry
            if ((result["league"], result["teams"], utc(result["kickoff"])) ==
                    (target["league"], target["teams"], kickoff)
                    and kickoff < utc(result["settled_at"]) <= received < cutoff):
                outcomes[event] = {**market_labels(*result["score"]),
                                   "MSX": int(result["score"][0] == result["score"][1])}
                reason = "VERIFIED_RESULT"
            else:
                reason = "RESULT_IDENTITY_OR_TIMING_MISMATCH"
        statuses[event] = reason

    groups = defaultdict(list)
    for (event, market, method), (_, p, quote) in estimates.items():
        if event in outcomes:
            groups[market, method].append((p, outcomes[event][market], quote))
    metrics = defaultdict(dict)
    for (market, method), rows in sorted(groups.items()):
        bins = defaultdict(list)
        for p, actual, _ in rows:
            bins[min(int(p*10), 9)].append(p-actual)
        high = [row for row in rows if row[0] >= .70]
        positive = [(y, q["decimal_odds"]) for p, y, q in high if q and q["decimal_odds"] > 1.19
                    and p > 1/q["decimal_odds"]]
        metrics[market][method] = {
            "examples": len(rows), "brier": mean((p-y)**2 for p, y, _ in rows),
            "log_loss": -mean(math.log(max(1e-15, p if y else 1-p)) for p, y, _ in rows),
            "ece": sum(abs(sum(group)) for group in bins.values()) / len(rows),
            "at_least_70": len(high), "hits": sum(y for _, y, _ in high),
            "verified_price_count": sum(q is not None for _, _, q in high),
            "positive_edge_count": len(positive),
            "hypothetical_net_per_pick": mean(y*odds-1 for y, odds in positive) if positive else None}
    return {"scope": "RESEARCH_ONLY", "fixtures": statuses, "verified_fixtures": len(outcomes),
            "markets": metrics, "production_samples_added": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs="+")
    parser.add_argument("--settlement-packs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--collect-official", action="store_true")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    matches, estimates = read_arms(args.archives, now)
    verified, conflicts = {}, set()
    archive_history(args.settlement_packs, [], now, verified_outcomes=verified, conflicts=conflicts)
    args.output.mkdir(parents=True, exist_ok=False)
    collection = None
    if args.collect_official:
        collection = collect_due(matches, verified, conflicts, args.output, now)
        now = datetime.now(timezone.utc)
        archive_history(args.output, [], now, verified_outcomes=verified, conflicts=conflicts)
    report = evaluate(matches, estimates, verified, conflicts, now)
    report.update(cutoff=now.isoformat(), collection=collection)
    raw = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    atomic_write(args.output/"report.json", raw)
    atomic_write(args.output/"seal.json", json.dumps(
        {"sha256": {"report.json": hashlib.sha256(raw).hexdigest()}}, indent=2).encode())


if __name__ == "__main__":
    main()
