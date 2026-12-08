"""Compare research-only break-even margins on a common sealed price cohort."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path

from ex_history_archive import atomic_write, utc
from ex_historical_features import market_labels
from ex_performance_v1 import KEYS
from run_ex_prospective_pipeline import archive_history

MARGINS = {"0_pp": Decimal("0"), "2_pp": Decimal("0.02"), "4_pp": Decimal("0.04")}
SCOPE = "RESEARCH_ONLY_PRICE_EDGE_FIXED_UNIT"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_sealed(path, manifest, name):
    raw = (path / name).read_bytes()
    if digest(raw) != manifest[name]:
        raise ValueError(f"Evidence hash mismatch: {path / name}")
    return raw


def csv_rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


def capture(run, now):
    audit = json.loads((run / "decision-audit.json").read_bytes())
    decided = utc(audit["completed_at"])
    if decided > now:
        raise ValueError(f"Future decision timestamp: {run}")
    manifest = audit["sha256"]
    market_data = read_sealed(run, manifest, "live-markets.csv")
    approved_data = read_sealed(run, manifest, "playable-selections.csv")
    market_rows = csv_rows(market_data)
    by_market = {(r["event"], r["market"]): r for r in market_rows}
    if len(by_market) != len(market_rows):
        raise ValueError(f"Duplicate market rows: {run}")

    excluded = Counter()
    rows = {}
    for decision in csv_rows(approved_data):
        key = decision["event"], decision["market"]
        market = by_market[key]
        if decision["approval"] not in {"EX FINAL", "V1_APPROVED_SELECTION"} or key[1] not in KEYS:
            raise ValueError(f"Unsupported approved selection: {key}")
        if decision["TRT"] != market["kickoff_trt"]:
            raise ValueError(f"Decision kickoff mismatch: {key}")
        kickoff = datetime.fromisoformat(decision["TRT"]).astimezone(timezone.utc)
        if not decided < now < kickoff:
            excluded["capture_outside_prematch_window"] += 1
            continue
        p = Decimal(decision["calibrated_probability"])
        price = Decimal(decision["decimal_odds"])
        if not p.is_finite() or not price.is_finite() or not Decimal(".70") < p <= 1 or not Decimal("1.19") < price:
            excluded["probability_or_price_floor"] += 1
            continue
        quotes = [q for q in json.loads(market["verified_quotes"])
                  if q["market"] == key[1] and Decimal(str(q["decimal_odds"])) == price
                  and kickoff - timedelta(hours=48) <= utc(q["observed_at"]) < decided]
        if len({q["bookmaker"] for q in quotes}) != 1:
            excluded["missing_or_ambiguous_live_price"] += 1
            continue
        quote = max(quotes, key=lambda q: utc(q["observed_at"]))
        break_even = 1 / price
        edge = p - break_even
        row = {"event": key[0], "market": key[1], "league": market["league"],
               "kickoff_utc": kickoff.isoformat(), "decision_at": decided.isoformat(),
               "calibrated_probability": str(p), "decimal_odds": str(price),
               "break_even": str(break_even), "edge": str(edge),
               "approval": decision["approval"], "quote": quote,
               "passes": [name for name, margin in MARGINS.items() if edge > 0 and edge >= margin]}
        if key in rows:
            prior = rows[key]
            if prior["approval"] == row["approval"]:
                raise ValueError(f"Duplicate approved selection: {key}")
            if prior["approval"] == "EX FINAL":
                continue
        rows[key] = row

    return {
        "scope": SCOPE, "sealed_at": now.isoformat(),
        "margins": {name: str(value) for name, value in MARGINS.items()},
        "input_hashes": {name: manifest[name] for name in ("live-markets.csv", "playable-selections.csv")},
        "model_above_70": sum(bool(r["research_probability"]) and
                              Decimal(r["research_probability"]) > Decimal(".70") for r in market_rows),
        "capture_exclusions": dict(excluded),
        "rows": list(rows.values()),
    }


def evaluate(packs, verified, now):
    selections = {}
    for pack in packs:
        manifest = json.loads((pack / "seal.json").read_bytes())["sha256"]
        report = json.loads(read_sealed(pack, manifest, "report.json"))
        if report["scope"] != SCOPE or report["margins"] != {k: str(v) for k, v in MARGINS.items()}:
            raise ValueError(f"Incompatible pilot cohort: {pack}")
        seal = utc(report["sealed_at"])
        if seal > now:
            raise ValueError(f"Future pilot seal: {pack}")
        for row in report["rows"]:
            key = row["event"], row["market"]
            if not utc(row["decision_at"]) < seal < utc(row["kickoff_utc"]):
                raise ValueError(f"Invalid pilot seal timing: {key}")
            old = selections.get(key)
            if old is None or seal < old[0]:
                selections[key] = seal, row
            elif seal == old[0] and row != old[1]:
                raise ValueError(f"Conflicting same-time pilot selections: {key}")

    results = {}
    for arm in MARGINS:
        selected = [row for _, row in selections.values() if arm in row["passes"]]
        wins, returns = [], []
        for row in selected:
            entry = verified.get(row["event"])
            if not entry:
                continue
            available, score, _ = entry
            kickoff = utc(row["kickoff_utc"])
            if (score["league"] != row["league"] or utc(score["kickoff"]) != kickoff
                    or not kickoff < utc(score["settled_at"]) <= available < now):
                continue
            won = market_labels(*score["score"])[row["market"]]
            wins.append(won)
            returns.append(Decimal(row["decimal_odds"]) - 1 if won else Decimal(-1))
        results[arm] = {
            "unique_matches": len({row["event"] for row in selected}),
            "selections": len(selected), "verified": len(wins), "pending": len(selected) - len(wins),
            "hits": sum(wins), "hit_rate": sum(wins) / len(wins) if wins else None,
            "net_units": float(sum(returns)) if returns else None,
            "return_per_unit": float(sum(returns) / len(returns)) if returns else None,
        }
    return {"scope": SCOPE, "cutoff_utc": now.isoformat(), "results": results}


def write_report(output, report):
    output.mkdir(parents=True, exist_ok=False)
    raw = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    atomic_write(output / "report.json", raw)
    atomic_write(output / "seal.json", (json.dumps({"sha256": {"report.json": digest(raw)}}) + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_subparsers(dest="mode", required=True)
    freeze = mode.add_parser("capture")
    freeze.add_argument("daily_run", type=Path)
    settle = mode.add_parser("evaluate")
    settle.add_argument("packs", type=Path, nargs="+")
    settle.add_argument("--settlement-packs", type=Path, required=True)
    for sub in (freeze, settle):
        sub.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    if args.mode == "capture":
        report = capture(args.daily_run, now)
    else:
        if not args.settlement_packs.is_dir():
            parser.error("Verified settlement pack directory is missing")
        verified = {}
        archive_history(args.settlement_packs, [], now, verified_outcomes=verified, conflicts=set())
        report = evaluate(args.packs, verified, now)
    write_report(args.output, report)


if __name__ == "__main__":
    main()
