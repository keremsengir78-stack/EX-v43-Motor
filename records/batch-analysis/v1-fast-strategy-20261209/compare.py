"""Compare logged V1 calibration models and seal a forward research cohort."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import mean

from ex_history_archive import utc
from ex_model_challengers import date_partitions, fit_offset, sigmoid
from ex_price_feeds import best_quote
from research.performance_v1_approval import paired_outcomes, sealed_predictions
from research.prematch_evidence_review import sealed_file
from run_ex_prospective_pipeline import archive_history

MARKETS = ("2.5_UST", "KG_VAR")
METHODS = ("raw_v1", "intercept_only", "identity_regularized_slope")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def logit(probability):
    value = min(1 - 1e-9, max(1e-9, probability))
    return math.log(value / (1 - value))


def fit_models(rows):
    data = [(logit(r["weighted_score"]), r["outcome"]) for r in rows]
    if not data or len({y for _, y in data}) < 2:
        return {"raw_v1": (0., 1.)}
    intercept, = fit_offset([(p, y, (1.,)) for p, y in data], 1)
    offset, slope_delta = fit_offset([(p, y, (1., p)) for p, y in data], 2)
    models = {"raw_v1": (0., 1.), "intercept_only": (intercept, 1.)}
    if 1 + slope_delta > 0:
        models["identity_regularized_slope"] = (offset, 1 + slope_delta)
    return models


def estimate(row, method, coefficients):
    raw = row["weighted_score"]
    return raw if method == "raw_v1" else sigmoid(coefficients[0] + coefficients[1] * logit(raw))


def priced_quote(row, prices, cutoff):
    key = row["fixture_id"], row["market"], row["competition"], utc(row["kickoff_at"])
    start = key[3] - timedelta(hours=48)
    return best_quote(prices.get(key, ()), row["market"], cutoff.isoformat(), starts_at=start)


def metrics(rows, method, coefficients, prices):
    if not rows:
        return None
    samples = [(estimate(row, method, coefficients), row) for row in rows]
    bins = defaultdict(list)
    for p, row in samples:
        bins[min(9, int(p * 10))].append((p, row["outcome"]))
    picks = [(p, r) for p, r in samples if p >= .70]
    seen = [(p, r, priced_quote(r, prices, utc(r["kickoff_at"]))) for p, r in picks]
    edges = [(r["outcome"], q["decimal_odds"]) for p, r, q in seen
             if q and q["decimal_odds"] > 1.19 and p > 1 / q["decimal_odds"]]
    return {
        "n": len(rows), "brier": mean((p - r["outcome"]) ** 2 for p, r in samples),
        "log_loss": -mean(math.log(max(1e-15, p if r["outcome"] else 1-p)) for p, r in samples),
        "ece": sum(abs(sum(p-y for p, y in chunk)) for chunk in bins.values()) / len(rows),
        "at_least_70": len(picks), "hits": sum(r["outcome"] for _,r in picks),
        "hit_rate": mean(r["outcome"] for _, r in picks) if picks else None,
        "verified_prices": sum(q is not None for _, _, q in seen),
        "positive_price_edge": len(edges),
        "hypothetical_net_per_pick": mean(y * odds - 1 for y, odds in edges) if edges else None,
    }


def chronological(rows, prices, *, enforce_observed_results):
    split = date_partitions(sorted((r["kickoff_at"][:10], r["fixture_id"], r) for r in rows))
    if split is None:
        return {"status": "INSUFFICIENT_MATCH_DAYS"}
    train, validation, test = ([r for _, _, r in block] for block in split)
    first_validation = min(utc(r["predicted_at"]) for r in validation)
    first_test = min(utc(r["predicted_at"]) for r in test)
    nominal = [len(train), len(validation), len(test)]
    if enforce_observed_results:
        train = [r for r in train if utc(r["settled_at"]) < first_validation]
        validation = [r for r in validation if utc(r["settled_at"]) < first_test]
    counts = [len(train), len(validation), len(test)]
    result = {"nominal_split": nominal, "used_split": counts,
              "status": "COMPARED" if all(counts) else "INSUFFICIENT_TIMESTAMPED_SPLIT"}
    if not all(counts):
        return result
    models = fit_models(train)
    validation_metrics = {m: metrics(validation, m, c, prices) for m, c in models.items()}
    selected = min(validation_metrics, key=lambda m: validation_metrics[m]["brier"])
    result.update(validation=validation_metrics, selected_on_validation=selected,
                  test={m: metrics(test, m, c, prices) for m, c in models.items()})
    return result


def load_prices(audited_dirs, live_dirs):
    prices = defaultdict(list)
    audits = []
    for path in audited_dirs:
        csv_raw = (path / "live-markets.csv").read_bytes()
        digest = json.loads((path / "decision-audit.json").read_bytes())["sha256"]["live-markets.csv"]
        if sha(csv_raw) != digest:
            raise ValueError(f"Invalid market archive seal: {path}")
        audits.append({"archive": path.name, "sha256": digest})
        for row in csv.DictReader(io.StringIO(csv_raw.decode())):
            key = row["event"], row["market"], row["league"], datetime.fromisoformat(row["kickoff_trt"])
            prices[key].extend(json.loads(row["verified_quotes"]))
    for path in live_dirs:
        raw = (path / "daily-analysis.json").read_bytes()
        audits.append({"archive": path.name, "sha256": sha(raw)})
        for row in json.loads(raw):
            fixture = row["fixture"]
            for market in MARKETS:
                key = fixture["event_id"], market, fixture["league"], utc(fixture["kickoff_at"])
                prices[key].extend(row["market_values"][market]["observed_quotes"])
    return prices, audits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("forecast_paths", type=Path, help="JSON list of original and additive archive paths")
    parser.add_argument("settlements", type=Path)
    parser.add_argument("--prices", type=Path, action="append", default=[])
    parser.add_argument("--live", type=Path, action="append", default=[])
    parser.add_argument("--cutoff", type=utc)
    parser.add_argument("--ex-g-preflight", type=Path)
    args = parser.parse_args()
    now = args.cutoff or datetime.now(timezone.utc)
    primary, *additions = map(Path, json.loads(args.forecast_paths.read_bytes()))
    predictions = sealed_predictions(primary, additions, now)
    names = {}
    for path in (primary, *additions):
        for fixture in sealed_file(path, "report.json")["fixtures"]:
            names.setdefault(fixture["event_id"], fixture["names"])
    results, conflicts = {}, set()
    archive_history(args.settlements, [], now, verified_outcomes=results, conflicts=conflicts)
    pairs = paired_outcomes(predictions, results, now)
    prices, price_inputs = load_prices(args.prices, args.live)
    forward, reports = [], {}
    for market in MARKETS:
        history = [r for r in pairs if r["market"] == market]
        strict = chronological(history, prices, enforce_observed_results=True)
        diagnostic = chronological(history, prices, enforce_observed_results=False)
        models = fit_models(history)
        live = [r for r in predictions.values() if r["market"] == market
                and now < utc(r["kickoff_at"]) <= now + timedelta(hours=48)]
        reports[market] = {"verified_history": len(history), "strict": strict,
                           "retrospective_diagnostic": diagnostic, "forward_coefficients": models}
        for row in live:
            quote = priced_quote(row, prices, now)
            scores = {}
            for method, coefficients in models.items():
                p = estimate(row, method, coefficients)
                scores[method] = {"probability": p, "at_least_70": p >= .70,
                                  "ex_d": p - 1 / quote["decimal_odds"] if quote else None}
            forward.append({**row, "teams_display": names[row["fixture_id"]], "quote": quote, "scores": scores})
    front = {}
    for market in MARKETS:
        front[market] = {}
        for method in METHODS:
            picks = [r for r in forward if r["market"] == market and r["scores"].get(method, {}).get("at_least_70")]
            front[market][method] = {"matches_at_least_70": len(picks),
                "with_price": sum(r["quote"] is not None for r in picks),
                "positive_edge": sum(r["quote"] is not None and r["quote"]["decimal_odds"] > 1.19
                                     and r["scores"][method]["ex_d"] > 0 for r in picks)}
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"scope": "RESEARCH_ONLY", "cutoff": now.isoformat(), "production_approved": False,
              "forward_models_selected_for_approval": [], "result_conflicts": sorted(conflicts), "markets": reports,
              "forecast_inputs": [{"archive": p.name, "sha256": sha((p / "report.json").read_bytes())}
                                  for p in [primary, *additions]],
              "price_inputs": price_inputs, "forward_funnel": front,
              "forward_distinct_matches": len({r["fixture_id"] for r in forward})}
    if args.ex_g_preflight:
        preflight = sealed_file(args.ex_g_preflight, "report.json")
        report["ex_g_preflight"] = {
            "sha256": sha((args.ex_g_preflight / "report.json").read_bytes()),
            "cutoff_trt": preflight["audit_started_trt"],
            "markets": preflight["markets"],
            "decisions": preflight["decisions"],
            "live_window_opens_trt": sorted({row["live_opens_trt"] for row in preflight["market_rows"]}),
            "eligible_production_markets": sum(row["production_score"]["status"] == "ELIGIBLE_PRECALIBRATION"
                                               for row in preflight["market_rows"]),
        }
    for name, payload in (("report.json", report), ("forward.json", forward)):
        (args.output / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"history": reports, "forward": front, "matches": report["forward_distinct_matches"]}, indent=2))


if __name__ == "__main__":
    main()
