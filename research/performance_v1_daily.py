"""Query an inclusive Istanbul date range, preserving forecasts already sealed."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from ex_historical_features import market_labels
from ex_history_archive import atomic_write, utc
from ex_leagues import APPROVED_LEAGUES
from ex_espn_provider import ESPN_LEAGUES
from ex_performance_v1 import CANDIDATE, KEYS, forecast, replay
from research.performance_v1_approval import SETTINGS, run as approve_v1, sealed_predictions
from research.performance_v1_settlement import main as settle
from research.research_directions import write_directions
from research.division_transition import forecast_transitions
from research.short_form_challenger import (evaluate_challenger, forecast_short, prior_challengers, seal_challenger)
from research.prematch_evidence_review import TRT, sealed_file, write_final_selections
from run_ex_prospective_pipeline import portable_facts


def target_days(now, start_date=None, end_date=None):
    today = now.astimezone(TRT).date()
    first = start_date or today
    last = end_date or (first + timedelta(days=1))
    if first < today or last < first or last > (now + timedelta(hours=96)).astimezone(TRT).date():
        raise ValueError("Select an inclusive TRT range from today through the 96-hour horizon")
    return tuple((first + timedelta(days=offset)).isoformat()
                 for offset in range((last-first).days+1))


def observed_league_reference(facts, competition, cutoff):
    """Calculate a pre-match benchmark from results available at this cutoff."""
    totals = Counter()
    count = 0
    for fact in facts:
        if (fact["competition"] == competition and fact["score"] is not None
                and fact["finished"] is not None
                and max(fact["finished"], fact["captured_at"]) < cutoff):
            totals.update(market_labels(*fact["score"]))
            count += 1
    if count < 30:
        return None, count
    return {market: totals[market] / count for market in KEYS}, count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("settlements", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("facts", type=Path)
    parser.add_argument("--from-trt", type=date.fromisoformat)
    parser.add_argument("--through-trt", type=date.fromisoformat)
    parser.add_argument("--addition", type=Path, action="append", default=[])
    parser.add_argument("--short-form-addition", type=Path, action="append", default=[])
    parser.add_argument("--use-capture", type=Path, action="append", default=[])
    parser.add_argument("--domestic-packs", type=Path)
    parser.add_argument("--cup-form-package", type=Path)
    parser.add_argument("--prior-form-reviews", type=Path)
    parser.add_argument("--weekly-scoreboards", type=Path)
    parser.add_argument("--official-calendar-package", type=Path, action="append", default=[])
    parser.add_argument("--auto-official", action="store_true")
    parser.add_argument("--price-edge-pilot", action="store_true")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    try:
        days = target_days(now, args.from_trt, args.through_trt)
    except ValueError as error:
        parser.error(str(error))
    start, end = [datetime.combine(date.fromisoformat(day), time(), TRT).astimezone(timezone.utc)
                  for day in (days[0], (date.fromisoformat(days[-1])+timedelta(days=1)).isoformat())]
    args.output.mkdir(parents=True, exist_ok=True)
    if (args.output / "seal.json").exists():
        parser.error("Output already has a forecast seal. Use a fresh run directory.")
    previous = {}
    for path in (args.original, *args.addition):
        for row in sealed_file(path, "report.json")["fixtures"]:
            previous[row["event_id"]] = row
    seals = sealed_predictions(args.original, args.addition, now)
    live = {}
    errors = []
    boards_read = []
    sources_by_event = {}
    input_fingerprints = {}
    captures = {json.loads(p.read_bytes())["day"]:p for p in args.use_capture}
    refs = {row["league"]: row["league_reference"]
            for row in sealed_file(args.original, "report.json")["fixtures"] if row.get("league_reference")}
    live_references = {}
    short_form = {}
    transitions = {}
    short_targets = {}
    previous_challengers = prior_challengers((args.original, *args.addition, *args.short_form_addition))
    direction_references = {}
    direction_issues = {}
    last_day = (end - timedelta(seconds=1)).date()
    for offset in range((last_day - start.date()).days + 1):
        utc_day = (start.date() + timedelta(days=offset)).isoformat()
        output = args.output / utc_day
        output.mkdir(exist_ok=True)
        request = ["--capture",str(captures[utc_day])] if utc_day in captures else ["--daily-capture",utc_day]
        cmd = [sys.executable, "run_ex_prospective_pipeline.py", *request, "--output-dir", str(output),
               "--cache", str(args.cache), "--historical-facts", str(args.facts), "--prior-settlements",
               str(args.settlements), "--export-v1-research-inputs"]
        if args.domestic_packs:
            cmd.extend(["--domestic-packs",str(args.domestic_packs)])
        if args.prior_form_reviews:
            cmd.extend(["--prior-form-reviews", str(args.prior_form_reviews)])
        if args.cup_form_package:
            cmd.extend(["--cup-form-package", str(args.cup_form_package)])
        if args.weekly_scoreboards:
            cmd.extend(["--weekly-scoreboards",str(args.weekly_scoreboards)])
        for package in args.official_calendar_package:
            cmd.extend(["--official-calendar-package",str(package)])
        with (output / "console.log").open("w") as log:
            result = subprocess.run(cmd, stdout=log, stderr=log, check=False)
        if result.returncode:
            errors.append({"date":utc_day,"error":"daily pipeline failed","returncode":result.returncode})
            continue
        facts_path = output / "v1-research-inputs.jsonl"
        facts = portable_facts(facts_path)
        facts_sha256 = hashlib.sha256(facts_path.read_bytes()).hexdigest()
        day_references = {}
        capture = json.loads((captures.get(utc_day) or (output/"capture.json")).read_bytes())
        for league, board_report in capture["reports"].items():
            boards_read.append({"utc_date":utc_day, "league":league, **board_report["board"]})
        daily_report = json.loads((output / "report.json").read_bytes())
        errors.extend(daily_report["capture_source_errors"])
        daily = [row for row in json.loads((output / "daily-analysis.json").read_bytes())
                 if start <= utc(row["fixture"]["kickoff_at"]) < end]
        available_ids = {row["fixture"]["event_id"] for row in daily}
        for league, board_report in capture["reports"].items():
            meta = board_report["board"]
            try:
                raw = (args.cache / "raw" / meta["sha256"]).read_bytes()
                if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
                    raise ValueError("Provider board does not match its capture")
                board_events = json.loads(raw)["events"]
            except (OSError, ValueError, KeyError) as error:
                errors.append({"date": utc_day, "league": league, "error": str(error)})
                continue
            for event in board_events:
                kickoff = utc(event["date"])
                if (event["id"] in available_ids or not start <= kickoff < end
                        or event["status"]["type"]["name"] != "STATUS_SCHEDULED"
                        or kickoff <= now):
                    continue
                fixture, = event["competitions"]
                names = {side["homeAway"]:side["team"]["displayName"] for side in fixture["competitors"]}
                errors.append({"event":event["id"],"league":league,"kickoff_trt":kickoff.astimezone(TRT).isoformat(),
                               "names":names,"error":("OUTSIDE_96_HOUR_WINDOW" if kickoff > now+timedelta(hours=96)
                                                       else "PREMATCH_SUMMARY_OR_DAILY_INPUT_UNAVAILABLE")})
        targets = []
        comparison_targets = []
        transition_targets = []
        for row in daily:
            f=row["fixture"]
            event=f["event_id"]
            target=dict(event_id=event, competition=APPROVED_LEAGUES[f["league"]][1],
                        teams=f["team_ids"], kickoff=utc(f["kickoff_at"]), as_of=utc(row["as_of"]))
            key = f["league"], target["as_of"]
            if key not in day_references:
                day_references[key] = observed_league_reference(facts, ESPN_LEAGUES[f["league"]], key[1])
            reference, sample = day_references[key]
            if reference is not None:
                direction_references[event] = reference, sample
            direction_issues[event] = ",".join(
                f"{side}:{details['reason']}"
                for side, details in (row.get("domestic_diagnostics") or {}).items()
                if details.get("reason"))
            old = previous.get(event)
            if old and (old["league"], old["teams"], utc(old["kickoff"])) != (
                    f["league"],f["team_ids"],target["kickoff"]):
                errors.append({"event":event,"error":"live identity conflict with original seal"})
                continue
            if not old or old.get("input_fingerprint"):
                targets.append(target)
                sources_by_event[event] = {
                    "board":capture["reports"][f["league"]]["board"],
                    "summary":row["observed_inputs"].get("summary_source"),
                    "facts_sha256":facts_sha256, "facts_path":f"{utc_day}/{facts_path.name}",
                }
            live[event] = (row, old, None)
            transition_targets.append(target)
            if event not in previous_challengers:
                comparison_targets.append(target)
                short_targets[event] = (facts_sha256, f"{utc_day}/{facts_path.name}")
        for event, candidate in forecast_transitions(facts, transition_targets):
            transitions[event] = {**candidate, "facts_sha256": facts_sha256,
                                  "facts_path": f"{utc_day}/{facts_path.name}"}
        short_form.update((target["event_id"], sample) for target, sample in forecast_short(facts, comparison_targets))
        crosschecked_clubs = {club for fact in facts if fact.get("crosscheck_sha256")
                              for club in fact["teams"].values()}
        standard = list(replay(facts, targets))
        covered = {target["event_id"] for target, _ in standard}
        retry = [target for target in targets if target["event_id"] not in covered
                 and target["competition"] == "uefa.champions"
                 and crosschecked_clubs.intersection(target["teams"].values())]
        for target, features in standard + list(replay(facts, retry, allow_ucl_support=True,
                                                        require_observed=True)):
            event=target["event_id"]
            row,old,_=live[event]
            marker = hashlib.sha256(json.dumps([SETTINGS, features],sort_keys=True).encode()).hexdigest()
            input_fingerprints[event] = marker
            if old and marker == old.get("input_fingerprint"):
                continue
            modeled=forecast(features,SETTINGS)[1]
            live[event]=(row,None,{m:modeled[k] for m,k in KEYS.items()})
            league = row["fixture"]["league"]
            if league not in refs:
                cutoff = target["as_of"]
                key = league, cutoff
                if key not in day_references:
                    day_references[key] = observed_league_reference(facts, ESPN_LEAGUES[league], cutoff)
                reference, count = day_references[key]
                if reference is not None:
                    live_references[event] = (reference, {
                        "method": "PREMATCH_LEAGUE_RATE_V1", "count": count,
                        "cutoff": cutoff.isoformat(), "facts_sha256": facts_sha256,
                        "facts_path": f"{utc_day}/{facts_path.name}",
                    })
    seal = datetime.now(timezone.utc)
    new = []
    transition_rows = []
    production = []
    table = []
    decisions = {}
    challenger_rows = []
    for event,(daily,old,v1) in sorted(live.items(),key=lambda pair:pair[1][0]["fixture"]["kickoff_at"]):
        f=daily["fixture"]
        kickoff=utc(f["kickoff_at"])
        if not old and seal >= kickoff:
            continue
        timestamp=kickoff.astimezone(TRT).isoformat()
        if old:
            values = old.get("displayed_markets") or old.get("performance_v1")
            model = old.get("displayed_model") or ("PERFORMANCE-V1" if values else None)
        else:
            values = v1 or daily["venue5_research"]
            model = "PERFORMANCE-V1" if v1 else "Saha-5" if values else None
            if values:
                reference, reference_source = live_references.get(event, (refs.get(f["league"]), None))
                new.append(dict(event_id=event, kickoff=kickoff.isoformat(), league=f["league"],
                    names={side:f[side] for side in ("home","away")},teams=f["team_ids"],
                    observed_at=daily["as_of"], performance_v1=v1, league_reference=reference,
                    league_reference_source=reference_source or (
                        {"method":"ORIGINAL_ARCHIVE_LEAGUE_RATE"} if reference is not None else
                        {"status":"LEAGUE_REFERENCE_INSUFFICIENT"}),
                    source_evidence=sources_by_event[event],
                    input_fingerprint=input_fingerprints.get(event),
                    displayed_model=model, displayed_markets=values))
        if event in transitions and utc(daily["as_of"]) <= seal < kickoff:
            transition_rows.append(dict(event_id=event, home=f["home"], away=f["away"], league=f["league"],
                kickoff_at=kickoff.isoformat(), observed_at=daily["as_of"], **transitions[event]))
        if event in short_form and utc(daily["as_of"]) <= seal < kickoff:
            digest, facts_path = short_targets[event]
            challenger_rows.append(dict(event_id=event, kickoff_at=kickoff.isoformat(), league=f["league"],
                teams=f["team_ids"], names={side:f[side] for side in ("home", "away")},
                observed_at=daily["as_of"], sealed_at=seal.isoformat(), facts_sha256=digest,
                facts_path=facts_path, current_model=values, current_model_name=model,
                current_model_original_reused=bool(old),
                league_reference=direction_references.get(event, (None, None))[0],
                **short_form[event]))
        if seal < kickoff and any(
                q["status"] == "ELIGIBLE_PRECALIBRATION" for q in daily["production_scores"].values()):
            production.append(daily)
        decisions[event] = {
            "row": {"event_id": event, "league": f["league"], "kickoff": kickoff.isoformat(),
                    "kickoff_trt": timestamp, "teams": f["team_ids"],
                    "names": {side: f[side] for side in ("home", "away")}},
            "fixture_status": "ESPN_IDENTITY_RECHECKED" if seal < kickoff else "ARCHIVE_ONLY_STARTED",
            "official_fixture": daily["fixture_evidence"], "live_window": daily["live_evidence_window"],
            "team_context": daily["observed_inputs"].get("fresh_team_context"),
            "context_acceptance": daily.get("context_acceptance"),
            "markets": {},
        }
        for market in KEYS:
            score=daily["production_scores"][market]
            gate=daily["auto_control_by_market"][market]
            odds = daily["market_values"][market]["observed_quotes"]
            decisions[event]["markets"][market] = {
                "model": model, "probability": (values or {}).get(market), "decision": gate, "odds": odds,
                "selected_quote": daily["market_values"][market].get("selected_quote"),
                "price_status": daily["market_values"][market].get("price_status"),
                **{key: daily["market_values"][market].get(key) for key in
                   ("reported_decimal_odds", "reported_price_method", "reported_price_quotes")},
                "research_publication": {"status": "PUBLISHABLE_RESEARCH" if values and seal < kickoff else "BLOCKED"},
            }
            table.append([event,timestamp,f["league"],f["home"],f["away"],market,model,
                           (values or {}).get(market),gate["status"],score["status"],
                           ";".join(gate["issues"]),bool(old),json.dumps(odds),
                           daily["market_values"][market]["reported_decimal_odds"],
                           daily["market_values"][market]["reported_price_method"]])
    for error in errors:
        if error.get("error") not in {"PREMATCH_SUMMARY_OR_DAILY_INPUT_UNAVAILABLE", "OUTSIDE_96_HOUR_WINDOW"} or error["event"] in decisions:
            continue
        for market in KEYS:
            table.append([error["event"],error["kickoff_trt"],error["league"],error["names"]["home"],
                          error["names"]["away"],market,None,None,"BLOCKED","BLOCKED",error["error"],False,"[]",None,None])
    table.sort(key=lambda row:(row[1],row[0],tuple(KEYS).index(row[5])))
    fields=["event","kickoff_trt","league","home","away","market","model","research_probability",
            "production_decision","production_score","issues","original_reused","verified_quotes","reported_decimal_odds","reported_price_method"]
    with (args.output/"live-markets.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(table)
    write_directions(args.output/"research-directions.csv", table, direction_references, direction_issues)
    if production:
        pack = args.output / "production" / seal.strftime("%Y%m%dT%H%M%S%fZ")
        publication = datetime.now(timezone.utc)
        eligible = [row for row in production if publication < utc(row["fixture"]["kickoff_at"])]
        if eligible:
            body = (json.dumps(eligible, indent=2)+"\n").encode()
            atomic_write(pack/"daily-analysis.json", body)
            atomic_write(pack/"receipt.json",(json.dumps({
                "name":"ex-prospective-forecasts", "created_at":publication.isoformat(),
                "sha256":hashlib.sha256(body).hexdigest()})+"\n").encode())
    league_counts = {league:{"fixtures":0,"calculated":0} for league in APPROVED_LEAGUES}
    for fixture in decisions.values():
        c = league_counts[fixture["row"]["league"]]
        c["fixtures"] += 1
        c["calculated"] += all(m["probability"] is not None for m in fixture["markets"].values())
    for event, league in {(r[0], r[2]) for r in table if r[0] not in decisions}:
        league_counts[league]["fixtures"] += 1
    report=dict(kind="PROSPECTIVE_RESEARCH",model=CANDIDATE,settings=SETTINGS,cutoff=now.isoformat(),
                sealed_at=seal.isoformat(),fixtures=new,days=days,errors=errors,boards_read=boards_read,league_counts=league_counts,
                live_matches=len(table)//4, original_sealed_matches=len({event for event,_ in seals}))
    raw=(json.dumps(report,indent=2)+"\n").encode()
    atomic_write(args.output/"report.json",raw)
    transition_path = args.output / "division-transition-research.json"
    atomic_write(transition_path, (json.dumps({"sealed_at": seal.isoformat(),
        "fixtures": transition_rows}, indent=2) + "\n").encode())
    with (args.output/"seal.json").open("w") as handle:
        facts_paths = {r["source_evidence"]["facts_path"] for r in new} | {r["facts_path"] for r in transition_rows}
        json.dump({"sealed_at":seal.isoformat(),"sha256":{
            name:hashlib.sha256((args.output/name).read_bytes()).hexdigest()
            for name in ("report.json","live-markets.csv",transition_path.name,*sorted(facts_paths))}},handle,indent=2)

    seal_challenger(args.output, challenger_rows, seal)
    cumulative_challengers = {**previous_challengers, **prior_challengers((args.output,))}
    with (args.output / "settlement-progress.json").open("w") as handle, redirect_stdout(handle):
        settlement_args = [str(args.original), str(args.settlements)]
        for path in (*args.addition, args.output):
            settlement_args.extend(["--addition", str(path)])
        settle(settlement_args + (["--auto-official"] if args.auto_official else []),
               research_fixtures=cumulative_challengers.values())

    observed = datetime.now(timezone.utc)
    challenger_quality = evaluate_challenger(cumulative_challengers.values(), args.settlements, observed)
    challenger_quality["current_run"] = {
        "fixtures": len(decisions), "new_predictions": sum(bool(r.get("markets")) for r in challenger_rows),
        "reused_predictions": sum(event in previous_challengers for event in decisions),
        "paired": sum(bool(r.get("markets") and r["current_model"]) for r in challenger_rows),
        "extra": sum(bool(r.get("markets") and not r["current_model"]) for r in challenger_rows),
        "high_by_market": {market: sum((r.get("markets") or {}).get(market, 0) >= .7
                                      for r in challenger_rows) for market in KEYS},
    }
    price_funnel = {market: Counter(high=0, verified_price=0, nonpass=0, raw_above_break_even=0)
                    for market in KEYS}
    high_events = set()
    for event, fixture in decisions.items():
        if fixture["fixture_status"] != "ESPN_IDENTITY_RECHECKED":
            continue
        candidate = cumulative_challengers.get(event)
        if not candidate:
            continue
        for market, value in candidate["markets"].items():
            if value < .70:
                continue
            high_events.add(event)
            item = fixture["markets"][market]
            price = (item["selected_quote"] or {}).get("decimal_odds")
            counts = price_funnel[market]
            counts["high"] += 1
            if price:
                counts["verified_price"] += 1
                if price > 1.19 and item["decision"]["status"] != "PASS":
                    counts["nonpass"] += 1
                    counts["raw_above_break_even"] += value > 1 / price
    challenger_quality["price_research_only"] = {
        "high_fixtures": len(high_events), "markets": price_funnel,
        "status": "RAW_PROBABILITIES_NO_APPROVAL",
    }
    atomic_write(args.output/"short-form-quality.json", (json.dumps(challenger_quality, indent=2)+"\n").encode())
    approval = approve_v1(args.original, [*args.addition,args.output], args.settlements, decisions, observed)
    atomic_write(args.output/"v1-approval.json", (json.dumps(approval, indent=2)+"\n").encode())
    write_final_selections(args.output/"final-selections.csv", decisions)
    with (args.output/"v1-approved-selections.csv").open("w",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("event","TRT","home","away","market","calibrated_probability","decimal_odds","decision"))
        for pick in approval["selections"]:
            writer.writerow([pick["event_id"],pick["kickoff_trt"],pick["match"]["home"],pick["match"]["away"],
                             pick["market"],pick["calibrated_probability"],pick["decimal_odds"],pick["status"]])
    funnel = {m:Counter(raw_high=0, verified_price=0, nonpass_with_price=0,
                       raw_high_nonpass_with_price=0, approved=0) for m in KEYS}
    candidates = []
    for fixture in decisions.values():
        if fixture["fixture_status"] == "ARCHIVE_ONLY_STARTED":
            continue
        for market,item in fixture["markets"].items():
            has_price = bool(item["odds"])
            nonpass = has_price and item["decision"]["status"] != "PASS"
            high = item["probability"] is not None and item["probability"] >= .70
            counts = funnel[market]
            counts["raw_high"] += high
            counts["verified_price"] += has_price
            counts["nonpass_with_price"] += nonpass
            counts["raw_high_nonpass_with_price"] += high and nonpass
            if high:
                candidates.append({**fixture["row"],"market":market,"model":item["model"],
                                   "probability":item["probability"],"decision":item["decision"]["status"]})
    for market,row in approval["markets"].items():
        funnel[market]["approved"] = row["approved_selections"]
        funnel[market]["calibrated_high"] = row["selection_funnel"]["calibrated_high"]
    candidates.sort(key=lambda row:(-row["probability"],row["event_id"],row["market"]))
    with (args.output/"research-candidates.csv").open("w",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("event","TRT","home","away","market","model","probability","decision"))
        for pick in candidates:
            writer.writerow([pick["event_id"],pick["kickoff_trt"],pick["names"]["home"],pick["names"]["away"],
                             pick["market"],pick["model"],pick["probability"],pick["decision"]])
    with (args.output/"playable-selections.csv").open("w",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("event","TRT","home","away","market","calibrated_probability","decimal_odds","approval"))
        for pick in approval["selections"]:
            writer.writerow([pick["event_id"],pick["kickoff_trt"],pick["match"]["home"],pick["match"]["away"],
                             pick["market"],pick["calibrated_probability"],pick["decimal_odds"],"V1_APPROVED_SELECTION"])
        for event, fixture in decisions.items():
            if fixture["fixture_status"] != "ESPN_IDENTITY_RECHECKED":
                continue
            row = fixture["row"]
            for market, item in fixture["markets"].items():
                gate = item["decision"]
                if gate["status"] == "FINAL" and gate["ex_final_allowed"] is True and item["selected_quote"]:
                    writer.writerow([event,row["kickoff_trt"],row["names"]["home"],row["names"]["away"],
                                     market,gate["ex_g"]["probability"],item["selected_quote"]["decimal_odds"],"EX FINAL"])
    files = ("report.json","live-markets.csv","research-directions.csv","seal.json","settlement-progress.json","v1-approval.json",
             "final-selections.csv","v1-approved-selections.csv","research-candidates.csv","playable-selections.csv",
             "short-form-challenger.json","short-form-seal.json","short-form-quality.json")
    audit = dict(funnel=funnel,completed_at=observed.isoformat(),
                 team_context={event: {"queries": item["team_context"], "accepted": item["context_acceptance"]}
                               for event, item in decisions.items() if item["team_context"] is not None},
                 sha256={name:hashlib.sha256((args.output/name).read_bytes()).hexdigest() for name in files})
    atomic_write(args.output/"decision-audit.json",(json.dumps(audit,indent=2)+"\n").encode())

    if args.price_edge_pilot:
        from research.price_edge_pilot import capture, write_report

        write_report(args.output / "price-edge-pilot", capture(args.output, datetime.now(timezone.utc)))
