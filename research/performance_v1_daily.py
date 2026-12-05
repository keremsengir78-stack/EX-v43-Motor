"""Run the next two Istanbul dates, preserving forecasts already sealed."""
import argparse
from contextlib import redirect_stdout
import csv
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from ex_history_archive import atomic_write, utc
from ex_leagues import APPROVED_LEAGUES
from ex_performance_v1 import CANDIDATE, KEYS, forecast, replay
from research.performance_v1_approval import SETTINGS, sealed_predictions
from research.performance_v1_settlement import main as settle
from research.prematch_evidence_review import TRT, next_trt_days, sealed_file
from run_ex_prospective_pipeline import portable_facts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("settlements", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("facts", type=Path)
    parser.add_argument("--addition", type=Path, action="append", default=[])
    parser.add_argument("--use-capture", type=Path, action="append", default=[])
    parser.add_argument("--domestic-packs", type=Path)
    parser.add_argument("--weekly-scoreboards", type=Path)
    parser.add_argument("--official-calendar-package", type=Path, action="append", default=[])
    parser.add_argument("--auto-official", action="store_true")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    days = next_trt_days(now)
    start, end = [datetime.combine(date.fromisoformat(day), time(), TRT).astimezone(timezone.utc)
                  for day in (days[0], (date.fromisoformat(days[1])+timedelta(days=1)).isoformat())]
    args.output.mkdir(parents=True, exist_ok=True)
    previous = {}
    for path in (args.original, *args.addition):
        for row in sealed_file(path, "report.json")["fixtures"]:
            previous[row["event_id"]] = row
    seals = sealed_predictions(args.original, args.addition, now)
    with (args.output / "settlement-progress.json").open("w") as handle, redirect_stdout(handle):
        settlement_args = [str(args.original), str(args.settlements)]
        for path in args.addition:
            settlement_args.extend(["--addition", str(path)])
        settle(settlement_args + (["--auto-official"] if args.auto_official else []))

    live = {}
    errors = []
    captures = {json.loads(p.read_bytes())["day"]:p for p in args.use_capture}
    refs = {row["league"]: row["league_reference"]
            for row in sealed_file(args.original, "report.json")["fixtures"] if row.get("league_reference")}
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
        if args.weekly_scoreboards:
            cmd.extend(["--weekly-scoreboards",str(args.weekly_scoreboards)])
        for package in args.official_calendar_package:
            cmd.extend(["--official-calendar-package",str(package)])
        with (output / "console.log").open("w") as log:
            result = subprocess.run(cmd, stdout=log, stderr=log, check=False)
        if result.returncode:
            errors.append({"date":utc_day,"error":"daily pipeline failed","returncode":result.returncode})
            continue
        facts = portable_facts(output / "v1-research-inputs.jsonl")
        daily_report = json.loads((output / "report.json").read_bytes())
        errors.extend(daily_report["capture_source_errors"])
        daily = [row for row in json.loads((output / "daily-analysis.json").read_bytes())
                 if start <= utc(row["fixture"]["kickoff_at"]) < end]
        targets = []
        for row in daily:
            f=row["fixture"]
            event=f["event_id"]
            target=dict(event_id=event, competition=APPROVED_LEAGUES[f["league"]][1],
                        teams=f["team_ids"], kickoff=utc(f["kickoff_at"]), as_of=utc(row["as_of"]))
            old = previous.get(event)
            if old and (old["league"], old["teams"], utc(old["kickoff"])) != (
                    f["league"],f["team_ids"],target["kickoff"]):
                errors.append({"event":event,"error":"live identity conflict with original seal"})
                continue
            if not old:
                targets.append(target)
            live[event] = (row, old, None)
        for target, features in replay(facts, targets):
            event=target["event_id"]
            row,old,_=live[event]
            modeled=forecast(features,SETTINGS)[1]
            live[event]=(row,old,{m:modeled[k] for m,k in KEYS.items()})
    seal = datetime.now(timezone.utc)
    new = []
    production = []
    table = []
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
            if v1:
                new.append(dict(event_id=event, kickoff=kickoff.isoformat(), league=f["league"],
                    names={side:f[side] for side in ("home","away")},teams=f["team_ids"],
                    observed_at=daily["as_of"], performance_v1=v1, league_reference=refs.get(f["league"])))
        if seal < kickoff and any(
                q["status"] == "ELIGIBLE_PRECALIBRATION" for q in daily["production_scores"].values()):
            production.append(daily)
        for market in KEYS:
            score=daily["production_scores"][market]
            gate=daily["auto_control_by_market"][market]
            table.append([event,timestamp,f["league"],f["home"],f["away"],market,model,
                           (values or {}).get(market),gate["status"],score["status"],
                           ";".join(gate["issues"]),bool(old)])
    fields=["event","kickoff_trt","league","home","away","market","model","research_probability",
            "production_decision","production_score","issues","original_reused"]
    with (args.output/"live-markets.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(table)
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
    report=dict(kind="PROSPECTIVE_RESEARCH",model=CANDIDATE,settings=SETTINGS,cutoff=now.isoformat(),
                sealed_at=seal.isoformat(),fixtures=new,days=days,errors=errors,
                live_matches=len(table)//4, original_sealed_matches=len({event for event,_ in seals}))
    raw=(json.dumps(report,indent=2)+"\n").encode()
    atomic_write(args.output/"report.json",raw)
    atomic_write(args.output/"seal.json",(json.dumps(dict(sealed_at=seal.isoformat(),sha256={
        name:hashlib.sha256((args.output/name).read_bytes()).hexdigest()
        for name in ("report.json","live-markets.csv","settlement-progress.json")}),indent=2)+"\n").encode())
