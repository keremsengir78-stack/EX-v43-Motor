"""Score a sealed prospective V1 batch against verified settlement packs."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from ex_history_archive import utc
from ex_performance_v1 import KEYS
from ex_research_components import metrics
from run_ex_prospective_pipeline import archive_history

METHODS = ("performance_v1", "league_reference")


def evaluate(batch, verified):
    sealed = utc(batch["sealed_at"])
    results = defaultdict(list)
    accepted = []
    seen = set()
    for fixture in batch["fixtures"]:
        event = fixture["event_id"]
        kickoff = utc(fixture["kickoff"])
        if event in seen or not utc(fixture["observed_at"]) <= sealed < kickoff:
            raise ValueError(f"Invalid prematch fixture {event}")
        seen.add(event)
        record = verified.get(event)
        if record is None:
            continue
        receipt_at, outcome, _ = record
        if (outcome["league"] != fixture["league"] or outcome["teams"] != fixture["teams"]
                or utc(outcome["kickoff"]) != kickoff
                or not kickoff < utc(outcome["settled_at"]) <= receipt_at):
            continue
        accepted.append(event)
        for market in KEYS:
            probabilities = [(fixture[method] or {}).get(market) for method in METHODS]
            if all(p is not None for p in probabilities):
                results[market].append((outcome["labels"][market], *probabilities))

    high = Counter((row["method"], row["market"]) for row in batch["candidates"])
    accepted_set = set(accepted)
    high_verified = defaultdict(list)
    for row in batch["candidates"]:
        if row["event_id"] in accepted_set:
            label = verified[row["event_id"]][1]["labels"][row["market"]]
            high_verified[row["method"], row["market"]].append(label)
    output = {}
    for market in KEYS:
        rows = results[market]
        labels = [{"label": row[0]} for row in rows]
        output[market] = {}
        for index, method in enumerate(METHODS, 1):
            probabilities = [row[index] for row in rows]
            report, _ = metrics(labels, probabilities) if rows else ({}, [])
            realized = [row[0] for row in rows]
            selected = [row[0] for row in rows if row[index] >= .70]
            if rows:
                report["log_loss"] = mean(-math.log(max(1e-12, p if y else 1-p))
                                          for p, y in zip(probabilities, realized, strict=True))
            output[market][method] = dict(report, paired_n=len(rows),
                                         high_candidates=high[method, market],
                                         high_verified=len(high_verified[method, market]),
                                         high_hits=sum(high_verified[method, market]),
                                         high_paired_verified=len(selected),
                                         high_paired_hits=sum(selected))
    return dict(verified_events=sorted(accepted), markets=output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("settlement_packs", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.batch / "seal.json").read_bytes())
    raw = (args.batch / "report.json").read_bytes()
    batch = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != manifest["sha256"]["report.json"]
            or manifest["sealed_at"] != batch["sealed_at"]):
        raise ValueError("Forecast report does not match its seal")
    verified = {}
    conflicts = set()
    archive_history(args.settlement_packs, [], datetime.now(timezone.utc),
                    verified_outcomes=verified, conflicts=conflicts)
    print(json.dumps(evaluate(batch, verified), indent=2))


if __name__ == "__main__":
    main()
