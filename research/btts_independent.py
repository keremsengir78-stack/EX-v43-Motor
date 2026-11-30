"""Freeze a KG VAR challenger and seal forward-only research predictions."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from ex_component_experiment import weekly_interval
from ex_history_archive import HistoryArchive, utc
from ex_leagues import APPROVED_LEAGUES
from ex_model_challengers import fit_offset, sigmoid
from ex_performance_v1 import forecast, replay
from run_ex_prematch_archive import RESEARCH_WINDOW, prematch_fixtures
from run_ex_prospective_pipeline import portable_facts

TRT = ZoneInfo("Europe/Istanbul")
CUTOFF = dt.datetime(2026, 11, 27, tzinfo=TRT)
FIRST_FORWARD_DAY = dt.datetime(2026, 11, 30, tzinfo=TRT)
BANDS = ((.65, .70), (.70, 1.01))
METHODS = ("joint_platt", "side_calibration")


def probability(value):
    return min(1 - 1e-12, max(1e-12, value))


def logit(value):
    value = probability(value)
    return math.log(value / (1 - value))


def losses(rows):
    return ([(p - y) ** 2 for p, y in rows],
            [-math.log(probability(p if y else 1 - p)) for p, y in rows])


def measure(rows):
    if not rows:
        return {"n": 0}
    brier, logloss = losses(rows)
    deciles = defaultdict(list)
    for p, y in rows:
        deciles[min(9, int(10 * p))].append(y-p)
    bands = []
    for low, high in BANDS:
        pairs = [(p, y) for p, y in rows if low <= p < high]
        bands.append({"n": len(pairs), "coverage": len(pairs)/len(rows),
                      "mean_p": mean(p for p, _ in pairs) if pairs else None,
                      "actual": mean(y for _, y in pairs) if pairs else None})
    return {"n": len(rows), "brier": mean(brier), "log_loss": mean(logloss),
            "mean_p": mean(p for p, _ in rows), "actual": mean(y for _, y in rows),
            "ece10": sum(abs(sum(values)) for values in deciles.values())/len(rows),
            "bands": bands}


def model_rows(facts, targets):
    totals, hits = Counter(), Counter()
    settled = iter(sorted((r for r in facts if r["score"] is not None and r["finished"] is not None),
                          key=lambda r: (r["finished"], r["event_id"])))
    prior = next(settled, None)
    for row, features in replay(facts, targets):
        while prior and prior["finished"] < row["as_of"]:
            comp = prior["competition"]
            totals[comp] += 1
            hits[comp] += int(min(prior["score"]) > 0)
            prior = next(settled, None)
        d, _ = forecast(features, (0, 0, 0, 1))
        comp = row["competition"]
        yield {**row, "home_p": -math.expm1(-d["lambda_home"]),
               "away_p": -math.expm1(-d["lambda_away"]), "ex": d["btts"],
               "league_n": totals[comp],
               "league": hits[comp]/totals[comp] if totals[comp] >= 30 else None}


def fit(rows):
    def part(key, outcome):
        inputs = [(logit(row[key]), outcome(row["score"])) for row in rows]
        return fit_offset([(p, y, (1, p)) for p, y in inputs], 2)
    return {"joint_platt": {"ex": part("ex", lambda s: min(s) > 0)},
            "side_calibration": {"home_p": part("home_p", lambda s: s[0] > 0),
                                 "away_p": part("away_p", lambda s: s[1] > 0)}}


def candidate(row, coefficients):
    return math.prod(sigmoid(logit(row[key]) * (1 + slope) + intercept)
                     for key, (intercept, slope) in coefficients.items())


def compare(rows, keys):
    common = [r for r in rows if all(r.get(k) is not None for k in keys)]
    metrics = {k: measure([(r[k], int(min(r["score"]) > 0)) for r in common]) for k in keys}
    dates = [(r["kickoff"].astimezone(TRT).date(),) for r in common]
    truth = [int(min(r["score"]) > 0) for r in common]
    baseline = losses(list(zip((r[keys[0]] for r in common), truth)))
    differences = {}
    for key in keys[1:]:
        other = losses(list(zip((r[key] for r in common), truth)))
        differences[key] = {name: {"difference": mean(b-a for a,b in zip(x,y)) if x else None,
                                   "weekly_99_interval": weekly_interval(dates,x,y)}
                            for name,x,y in zip(("brier","log_loss"),baseline,other,strict=True)}
    return {"common_n": len(common), "weekly_blocks": len({d[0].isocalendar()[:2] for d in dates}),
            "metrics": metrics, "difference_vs_ex": differences}


def historical(facts):
    rows = list(model_rows(facts, [{**r, "as_of": r["kickoff"]} for r in facts
                                  if r["score"] is not None and r["finished"] is not None]))
    dates = sorted({r["kickoff"].astimezone(TRT).date() for r in rows})
    split = dates[int(len(dates)*.7)]
    split_at = dt.datetime.combine(split, dt.time(), TRT)
    train = [r for r in rows if r["kickoff"] < split_at and r["finished"] < split_at]
    validation = [r for r in rows if r["kickoff"] >= split_at]
    if min(len(train),len(validation)) < 30:
        raise ValueError("insufficient chronological development data")
    params = fit(train)
    for row in validation:
        row.update({name: candidate(row, params[name]) for name in METHODS})
    comparison = compare(validation, ("ex","league",*METHODS))
    selected = min(METHODS, key=lambda n: (comparison["metrics"][n]["log_loss"],
                                          comparison["metrics"][n]["brier"], n))
    margins = {side: measure([(r[side+"_p"], int(r["score"][i] > 0)) for r in validation])
               for i, side in enumerate(("home", "away"))}
    return {"historical_reconstruction": True, "independent_test": False,
            "training_n": len(train), "validation_n": len(validation), "split_trt": str(split),
            "training_range": [min(r["kickoff"] for r in train), max(r["kickoff"] for r in train)],
            "validation_range": [min(r["kickoff"] for r in validation), max(r["kickoff"] for r in validation)],
            "marginals_validation": margins, "validation": comparison,
            "selected": selected, "coefficients": params[selected]}, validation


def capture(root, now):
    def board(item):
        league, slug, day = item
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard?dates={day:%Y%m%d}"
        cache = HistoryArchive(root/"boards"/f"{league}-{day}", 1)
        def parse(raw, stamp):
            return {"fixtures": prematch_fixtures(raw, stamp, day, slug, RESEARCH_WINDOW),
                    "events": json.loads(raw)["events"]}
        try:
            data, source = cache.get(url, parse)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            return [], {"league": league, "day": day, "error": str(exc), "url": url}
        by_id = {e["id"]: e for e in data["events"]}
        targets = []
        for event, kickoff, teams in data["fixtures"]:
            match, = by_id[event]["competitions"]
            if "POSTPON" in by_id[event]["status"]["type"].get("name", "").upper():
                continue
            markets = sorted({key for odds in (match.get("odds") or []) if isinstance(odds, dict) for key in odds})
            names = {club["homeAway"]: club["team"]["displayName"] for club in match["competitors"]}
            targets.append({"event_id": event, "kickoff": kickoff, "teams": teams,
                            "competition": slug, "as_of": utc(source["retrieved_at"]),
                            "fixture_source": source, "names": names, "provider_odds_keys": markets})
        return targets, {"league": league, "day": day, "source": source, "n": len(targets)}
    requests = [(league, entry[1], now.date()+dt.timedelta(days=i))
                for league, entry in APPROVED_LEAGUES.items() for i in range(5)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        packs = list(pool.map(board, requests))
    targets = {r["event_id"]: r for rows, _ in packs for r in rows}
    return list(targets.values()), [status for _,status in packs]


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("facts", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frozen", type=Path, help="sealed initial archive directory for later forecast batches")
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    facts = portable_facts(args.facts)
    if args.frozen:
        frozen = (args.frozen/"development.json").read_bytes()
        seal = json.loads((args.frozen/"seal.json").read_text())
        if hashlib.sha256(frozen).hexdigest() != seal["file_sha256"]["development.json"]:
            raise ValueError("frozen development hash mismatch")
        result = json.loads(frozen)
        if result["selected"] not in METHODS:
            raise ValueError("unknown frozen challenger")
        (out/"development.json").write_bytes(frozen)
    else:
        result, validation = historical([r for r in facts if r["kickoff"] < CUTOFF])
        result["facts_sha256"] = hashlib.sha256(args.facts.read_bytes()).hexdigest()
        result["facts_n"] = sum(r["kickoff"] < CUTOFF for r in facts)
        dump(out/"development.json", result)
        dump(out/"validation.json", [{k:r[k] for k in ("event_id","kickoff","competition","score","league","ex","home_p","away_p",*METHODS)}
                                    for r in validation])
    facts = [r for r in facts if r["kickoff"] < CUTOFF or r["kickoff"] >= FIRST_FORWARD_DAY]
    now = dt.datetime.now(dt.timezone.utc)
    targets, sources = capture(out, now)
    # At live inference use results actually observed before the collection.
    available = [r for r in facts if r["captured_at"] and r["captured_at"] < now]
    rows = list(model_rows(available, targets))
    instant = dt.datetime.now(dt.timezone.utc)
    forecasts = [{**r, "candidate": candidate(r, result["coefficients"])} for r in rows
                 if r["league"] is not None and r["as_of"] <= instant < r["kickoff"]]
    assert all("score" not in r for r in forecasts)
    dump(out/"forward-predictions.json", forecasts)
    dump(out/"forward-fixtures.json", {"all": targets, "sources": sources,
                                     "excluded": [{"event_id": r["event_id"],
                                                   "reason": "missing_full_form" if r["event_id"] not in {x["event_id"] for x in rows}
                                                   else "missing_league_baseline_or_kickoff_elapsed"}
                                                  for r in targets if r["event_id"] not in {x["event_id"] for x in forecasts}]})
    print(len(targets), len(forecasts), result["selected"])


if __name__ == "__main__":
    main()
