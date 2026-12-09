"""Compare V1 home/draw/away distributions without changing production."""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
import runpy
from statistics import mean

from ex_history_archive import utc
from ex_model_challengers import date_partitions
from research.performance_v1_approval import paired_outcomes, sealed_predictions
from research.prematch_evidence_review import sealed_file
from run_ex_prospective_pipeline import archive_history

TOOLS = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                           "v1-fast-strategy-20261209" / "compare.py"))
MARKETS = ("MS1", "MSX", "MS2")
SIDES = ("MS1", "MS2")


def distribution(home, away):
    draw = 1.0 - (home + away)
    if min(home, draw, away) < 0:
        raise ValueError("Inconsistent raw V1 distribution")
    return home, draw, away


def probabilities(raw, parameters):
    if parameters == (0., 0., 0.):
        return raw
    home, away, slope_delta = parameters
    logits = [(1. + slope_delta) * math.log(max(p, 1e-15)) + offset
              for p, offset in zip(raw, (home, 0., away), strict=True)]
    pivot = max(logits)
    weights = [math.exp(value - pivot) for value in logits]
    total = math.fsum(weights)
    return tuple(value / total for value in weights)


def fit(rows, *, fit_slope):
    """Penalized multinomial likelihood with a common positive log-odds slope."""
    params = [0., 0., 0.]
    features = [(row, tuple(math.log(max(p, 1e-15)) for p in row["raw"])) for row in rows]
    for _ in range(150):
        change = 0.
        for index in range(3 if fit_slope else 2):
            gradient, curvature = -params[index], 1.
            for row, logs in features:
                vector = ((1., 0., 0.), (0., 0., 1.), logs)[index]
                p = probabilities(row["raw"], tuple(params))
                expected = sum(x * weight for x, weight in zip(vector, p, strict=True))
                gradient += vector[row["outcome"]] - expected
                curvature += sum(weight * (x - expected) ** 2 for x, weight in zip(vector, p, strict=True))
            updated = params[index] + min(1., max(-1., gradient / curvature))
            if index == 2:
                updated = max(-.95, updated)
            change = max(change, abs(params[index] - updated))
            params[index] = updated
        if change < 1e-7:
            break
    return tuple(params)


def models(rows):
    result = {"raw_v1": (0., 0., 0.)}
    if len({row["outcome"] for row in rows}) > 1:
        result["class_offsets"] = fit(rows, fit_slope=False)
        result["identity_regularized_slope"] = fit(rows, fit_slope=True)
    return result


def measure(rows, params, prices):
    vectors = [(row, probabilities(row["raw"], params)) for row in rows]
    market_reports = {}
    for market in SIDES:
        index = MARKETS.index(market)
        values = [(row, vector[index], int(row["outcome"] == index)) for row, vector in vectors]
        bins = defaultdict(list)
        for _, p, actual in values:
            bins[min(9, int(p * 10))].append(p - actual)
        picks = [(row, p, actual) for row, p, actual in values if p >= .70]
        quoted = [(p, actual, TOOLS["priced_quote"]({**row, "market": market}, prices, utc(row["kickoff_at"])))
                  for row, p, actual in picks]
        edges = [(actual, q["decimal_odds"]) for p, actual, q in quoted
                 if q and q["decimal_odds"] > 1.19 and p > 1 / q["decimal_odds"]]
        market_reports[market] = {"n": len(rows), "at_least_70": len(picks),
                                  "hits": sum(actual for _, _, actual in picks),
                                  "hit_rate": mean(actual for _, _, actual in picks) if picks else None,
                                  "brier": mean((p - actual) ** 2 for _, p, actual in values),
                                  "log_loss": -mean(math.log(max(p if actual else 1-p, 1e-15))
                                                    for _, p, actual in values),
                                  "ece": sum(abs(sum(bin_values)) for bin_values in bins.values()) / len(rows),
                                  "verified_prices": sum(q is not None for _, _, q in quoted),
                                  "positive_price_edge": len(edges),
                                  "hypothetical_net_per_pick": mean(y * price - 1 for y, price in edges)
                                  if edges else None}
    return {"multiclass_log_loss": -mean(math.log(max(p[row["outcome"]], 1e-15)) for row, p in vectors),
            "multiclass_brier": mean(sum((p[i] - (i == row["outcome"])) ** 2 for i in range(3))
                                      for row, p in vectors),
            "markets": market_reports}


def compare(history, prices, strict):
    split = date_partitions(sorted((row["kickoff_at"][:10], row["fixture_id"], row) for row in history))
    if split is None:
        return {"status": "INSUFFICIENT_MATCH_DAYS"}
    train, validation, test = ([row for _, _, row in block] for block in split)
    if strict:
        validation_cut = min(utc(row["predicted_at"]) for row in validation)
        test_cut = min(utc(row["predicted_at"]) for row in test)
        train = [row for row in train if utc(row["settled_at"]) < validation_cut]
        validation = [row for row in validation if utc(row["settled_at"]) < test_cut]
    counts = list(map(len, (train, validation, test)))
    if not all(counts):
        return {"status": "INSUFFICIENT_TIMESTAMPED_SPLIT", "split": counts}
    fitted = models(train)
    valid = {method: measure(validation, params, prices) for method, params in fitted.items()}
    return {"status": "COMPARED", "split": counts, "validation": valid,
            "selected_on_validation": min(valid, key=lambda method: valid[method]["multiclass_log_loss"]),
            "test": {method: measure(test, params, prices) for method, params in fitted.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("forecast_paths", type=Path)
    parser.add_argument("settlements", type=Path)
    parser.add_argument("--prices", type=Path, action="append", default=[])
    parser.add_argument("--live", type=Path, action="append", default=[])
    parser.add_argument("--cutoff", type=utc)
    args = parser.parse_args()
    cutoff = args.cutoff or datetime.now(timezone.utc)
    primary, *additions = map(Path, json.loads(args.forecast_paths.read_bytes()))
    pred = sealed_predictions(primary, additions, cutoff)
    names = {}
    for path in (primary, *additions):
        for fixture in sealed_file(path, "report.json")["fixtures"]:
            names.setdefault(fixture["event_id"], fixture["names"])
    verified, conflicts = {}, set()
    archive_history(args.settlements, [], cutoff, verified_outcomes=verified, conflicts=conflicts)
    joined = {(row["fixture_id"], row["market"]): row for row in paired_outcomes(pred, verified, cutoff)}
    prices, price_inputs = TOOLS["load_prices"](args.prices, args.live)

    history, upcoming = [], []
    for (event, market), home in pred.items():
        if market != "MS1":
            continue
        away = pred.get((event, "MS2"))
        if not away or any(home[key] != away[key] for key in ("sealed_at", "kickoff_at", "competition", "teams")):
            continue
        base = {key: home[key] for key in ("fixture_id", "kickoff_at", "competition", "teams", "sealed_at")}
        base.update(names=names[event], raw=distribution(home["weighted_score"], away["weighted_score"]))
        outcome = joined.get((event, "MS1"))
        away_outcome = joined.get((event, "MS2"))
        if outcome and away_outcome:
            target = 0 if outcome["outcome"] else 2 if away_outcome["outcome"] else 1
            history.append({**base, "outcome": target, "predicted_at": outcome["predicted_at"],
                            "settled_at": outcome["settled_at"]})
        if cutoff < utc(base["kickoff_at"]) <= cutoff + timedelta(hours=48):
            upcoming.append(base)
    forward_models = models(history)
    forward = []
    for row in upcoming:
        scores, quotes = {}, {m: TOOLS["priced_quote"]({**row, "market": m}, prices, cutoff) for m in SIDES}
        for method, params in forward_models.items():
            p = probabilities(row["raw"], params)
            assert math.isclose(sum(p), 1.0, rel_tol=0, abs_tol=1e-12)
            scores[method] = {m: {"probability": p[i], "at_least_70": p[i] >= .70,
                                   "ex_d": p[i] - 1/quotes[m]["decimal_odds"]
                                   if quotes.get(m) else None}
                              for i, m in enumerate(MARKETS)}
        forward.append({**row, "quotes": quotes, "scores": scores})
    funnel = {}
    for method in forward_models:
        funnel[method] = {}
        for m in SIDES:
            picked = [r for r in forward if r["scores"][method][m]["at_least_70"]]
            funnel[method][m] = {"at_least_70": len(picked), "with_price": sum(bool(r["quotes"][m]) for r in picked),
                "positive_edge": sum(bool(r["quotes"][m]) and r["quotes"][m]["decimal_odds"] > 1.19
                                     and r["scores"][method][m]["ex_d"] > 0 for r in picked)}
    report = {"scope": "RESEARCH_ONLY", "cutoff": cutoff.isoformat(), "production_approved": False,
              "selected_for_approval": [], "verified_history": len(history), "forward_matches": len(forward),
              "strict": compare(history, prices, True), "retrospective_diagnostic": compare(history, prices, False),
              "forward_models": forward_models, "forward_funnel": funnel, "price_inputs": price_inputs,
              "forecast_inputs": [{"archive": p.name, "sha256": TOOLS["sha"]((p/"report.json").read_bytes())}
                                  for p in (primary, *additions)]}
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in (("report.json", report), ("forward.json", forward)):
        (args.output / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
