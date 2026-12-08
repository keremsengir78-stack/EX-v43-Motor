"""Compare sealed V1 coverage and isolated challenger arms."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from ex_history_archive import utc
from ex_historical_features import market_labels
from ex_leagues import APPROVED_LEAGUES
from ex_performance_v1 import KEYS, forecast, replay
from ex_research_components import metrics
from research.performance_v1_approval import SETTINGS
from research.v1_coverage_quality import alternatives
from run_ex_prospective_pipeline import portable_facts

TRT = ZoneInfo("Europe/Istanbul")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sealed_daily(path):
    manifest = json.loads((path / "seal.json").read_bytes())["sha256"]
    for name, sha in manifest.items():
        if digest((path / name).read_bytes()) != sha:
            raise ValueError(f"Daily evidence mismatch: {name}")
    return json.loads((path / "report.json").read_bytes()), manifest


def assess(data, market, arm):
    if not data:
        return None
    predictions = [d["arms"][arm][KEYS[market]] for d in data]
    actual = [d["labels"][market] for d in data]
    result, _ = metrics([{"label": y} for y in actual], predictions)
    hits = [y for y, p in zip(actual, predictions, strict=True) if p > .70]
    n, k = len(hits), sum(hits)
    interval = None
    if n:
        z = 1.96
        p = k / n
        center = (p + z*z/(2*n)) / (1+z*z/n)
        half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1+z*z/n)
        interval = [max(0., center-half), min(1., center+half)]
    return {**result, "n": len(data), "log_loss": -mean(math.log(max(1e-12, p if y else 1-p))
            for y,p in zip(actual,predictions,strict=True)), "over70_n":n, "over70_hits":k,
            "over70_wilson_95":interval}


def historical(facts, assume_lag=False):
    start, validation, test, end = map(date.fromisoformat, ("2026-08-01", "2026-10-01", "2026-10-25", "2026-11-24"))
    inputs = facts if not assume_lag else [
        {**r, "captured_at": r["kickoff"] + timedelta(days=7)} for r in facts]
    environments = defaultdict(list)
    for r in inputs:
        if (r["score"] is not None and r["finished"] and max(r["finished"],r["captured_at"]).date() < validation
                and start <= r["kickoff"].date()):
            environments[r["competition"]].append(sum(r["score"]))
    by_competition = defaultdict(list)
    all_targets = Counter()
    targets = []
    known = {v[1] for v in APPROVED_LEAGUES.values()}
    for r in facts:
        if r["competition"] in known and r["score"] is not None and start <= r["kickoff"].date() < end:
            targets.append(r)
            all_targets[r["competition"]] += 1
    exclusions = Counter()
    legacy = {r["event_id"] for r,_ in replay(inputs, targets, require_observed=True)}
    for r, features in replay(inputs, targets, allow_ucl_support=True, require_observed=True, exclusions=exclusions):
        train_goals = environments[r["competition"]]
        period = "train" if r["kickoff"].date() < validation else "validation" if r["kickoff"].date() < test else "test"
        arms = {"coverage_only":forecast(features, SETTINGS)[1]}
        if len(train_goals) >= 10 and period != "train":
            arms = alternatives(features, mean(train_goals))
        by_competition[r["competition"]].append({"period":period, "event":r["event_id"],"labels":market_labels(*r["score"]),
                                                "legacy": r["event_id"] in legacy,"arms":arms})
    results = {}
    for comp in sorted(known):
        rows = by_competition[comp]
        parts = {p:[r for r in rows if r["period"]==p] for p in ("train","validation","test")}
        current_test = parts["test"]
        test_common = [r for r in current_test if len(r["arms"])>1 and r["legacy"]]
        v = [r for r in parts["validation"] if len(r["arms"])>1 and r["legacy"]]
        markets = {}
        for market in KEYS:
            names = tuple(v[0]["arms"]) if v else ()
            validation_scores = {a:assess(v,market,a) for a in names}
            selected = min(names,key=lambda a:validation_scores[a]["brier"]) if names else None
            markets[market] = {"validation":validation_scores,"selected_before_test":selected,
                               "common_test":{a:assess(test_common,market,a) for a in names},
                               "coverage_only_new_test":assess([r for r in current_test if not r["legacy"]],market,"coverage_only")}
        results[comp] = {"labelled_targets":all_targets[comp], "split_counts":{p:len(v) for p,v in parts.items()},
                         "legacy_covered_total":sum(r["legacy"] for r in rows), "training_goal_n":len(environments[comp]),
                         "markets":markets}
    return {"mode":"ASSUMED_SEVEN_DAY_SCORE_AVAILABILITY" if assume_lag else "OBSERVED_SOURCE_TIMESTAMPS",
            "splits":{"from":str(start),"validation_from":str(validation),"test_from":str(test),"exclusive_end":str(end)},
            "exclusions":dict(exclusions),"competitions":results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("daily",type=Path)
    parser.add_argument("raw_boards",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    daily, manifest=sealed_daily(args.daily)
    facts=portable_facts(args.daily/"2026-12-09/v1-research-inputs.jsonl")
    cutoff=utc(daily["cutoff"])
    baseline={(r["event"],r["market"]):r for r in csv.DictReader((args.daily/"live-markets.csv").open())}
    targets=[]
    for entry in daily["boards_read"]:
        if entry["league"] not in {"UCL","es.1"} or entry["utc_date"] not in {"2026-12-08","2026-12-09"}:
            continue
        sha=entry["sha256"]
        raw=(args.raw_boards/sha).read_bytes()
        if digest(raw)!=sha: raise ValueError("Board SHA mismatch")
        for e in json.loads(raw)["events"]:
            k=utc(e["date"])
            if k.astimezone(TRT).date()!=date(2026,12,9) and e["id"]!="401915289":
                continue
            game,=e["competitions"]
            if game["id"]!=e["id"] or utc(game["date"])!=k:
                raise ValueError("Board identity mismatch")
            targets.append({"event_id":e["id"],"kickoff":k,"as_of":cutoff,"league":entry["league"],"source_sha256":sha,
                            "names":{r["homeAway"]:r["team"]["displayName"] for r in game["competitors"]},
                            "teams":{r["homeAway"]:r["team"]["id"] for r in game["competitors"]},
                            "competition":APPROVED_LEAGUES[entry["league"]][1]})
    assert len({r["event_id"] for r in targets})==len(targets)==11
    legacy={r["event_id"]:forecast(f,SETTINGS)[1] for r,f in replay(facts,targets,require_observed=True)}
    covered = {r["event_id"]: f for r,f in
               replay(facts,targets,require_observed=True,allow_ucl_support=True)}
    candidate = {event: forecast(f,SETTINGS)[1] for event, f in covered.items()}
    goal_training = defaultdict(list)
    for fact in facts:
        if (fact["score"] is not None and fact["finished"] and
                max(fact["finished"], fact["captured_at"]) < cutoff and
                date(2026,8,1) <= fact["kickoff"].date() < date(2026,10,1)):
            goal_training[fact["competition"]].append(sum(fact["score"]))
    comparison=[]
    for match in targets:
        event=match["event_id"]
        prior={m:baseline[event,m] for m in KEYS}
        for market,key in KEYS.items():
            row=prior[market]
            original=float(row["research_probability"]) if row["research_probability"] else None
            comparison.append({"event":event,"league":match["league"],"teams":match["names"],"market":market,
                               "kickoff_trt":match["kickoff"].astimezone(TRT).isoformat(),
                               "archived":original,"strict_v1_replay":legacy.get(event,{}).get(key),
                               "coverage_pilot":candidate.get(event,{}).get(key),
                               "price_observed":bool(json.loads(row["verified_quotes"])),
                               "production_decision":row["production_decision"],"production_issues":row["issues"],
                               "category":("missing_model_inputs" if original is None else
                                           "above_70_blocked_or_price_open" if original>.70 else "at_or_below_70")})
    observed = historical(facts)
    proxy = historical(facts,True)
    seal_time = datetime.now(timezone.utc)
    prospective = []
    for match in targets:
        event = match["event_id"]
        if event == "401915289" or not cutoff < seal_time < match["kickoff"] or event not in covered:
            continue
        goals = goal_training[match["competition"]]
        arms = alternatives(covered[event], mean(goals)) if len(goals) >= 10 else {"coverage_only":candidate[event]}
        prospective.append({"event":event,"names":match["names"],"sealed_at":seal_time.isoformat(),
                            "input_cutoff":cutoff.isoformat(),"kickoff_utc":match["kickoff"].isoformat(),
                            "board_sha256":match["source_sha256"],"training_goal_n":len(goals),
                            "v1":legacy.get(event),"research_arms":arms})
    report={"scope":"RESEARCH_ONLY_NON_PRODUCTION","prospective_research_forecasts":prospective,"archived_cutoff":daily["cutoff"],"source_seals":manifest,
            "target_source":targets,"comparison":comparison,
            "observed_historical_test":observed,"assumed_availability_test":proxy,
            "production_recommendation":"WAIT_FOR_INDEPENDENT_PROSPECTIVE_EVIDENCE"}
    args.out.mkdir(parents=True,exist_ok=False)
    raw=(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n").encode()
    (args.out/"report.json").write_bytes(raw)
    (args.out/"seal.json").write_text(json.dumps({"sha256":{"report.json":digest(raw)}},indent=2)+"\n")


if __name__=="__main__":
    main()
