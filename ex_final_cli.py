"""Run the normal EX evidence pipeline or audit a sealed market export."""

import argparse
from collections import Counter
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

from ex_decision import MARKETS
from ex_leagues import APPROVED_LEAGUES

DFB_PACKAGE_PATTERN = "evidence/dfb-*/fixtures.json"
TRT = ZoneInfo("Europe/Istanbul")
ROOT = Path(__file__).resolve().parent


def utc_days(start, end):
    first = dt.datetime.combine(start, dt.time.min, TRT).astimezone(dt.timezone.utc).date()
    last = (dt.datetime.combine(end + dt.timedelta(days=1), dt.time.min, TRT)
            .astimezone(dt.timezone.utc) - dt.timedelta(seconds=1)).date()
    return [first + dt.timedelta(days=offset) for offset in range((last - first).days + 1)]


def read_sealed(directory):
    seal = json.loads((directory / "seal.json").read_bytes())["sha256"]
    if not {"report.json", "markets.csv"} <= seal.keys():
        raise ValueError("Seal must cover the report and market table")
    for name, expected in seal.items():
        path = (directory / name).resolve()
        if not path.is_relative_to(directory.resolve()):
            raise ValueError("Seal references a file outside its package")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Seal mismatch: {name}")
    report = json.loads((directory / "report.json").read_bytes())
    with (directory / "markets.csv").open(newline="") as source:
        rows = list(csv.DictReader(source))
    return report, rows


def archive_rows(directory):
    report, rows = read_sealed(directory)
    cutoff = dt.datetime.fromisoformat(report["cutoff"])
    markets, queue = [], {}
    for row in rows:
        kickoff = dt.datetime.fromisoformat(row["kickoff_trt"])
        for side, audit in json.loads(row["form_audit"] or "{}").items():
            for window, events in audit.get("windows", {}).items():
                for event in events:
                    queue.setdefault(str(event["event_id"]), set()).add((row["event"], side, window))
        markets.append({
            **row, "cutoff_trt": cutoff.astimezone(TRT).isoformat(),
            "live_opens_trt": (kickoff - dt.timedelta(hours=48)).astimezone(TRT).isoformat(),
            "production_issues": json.loads(row["production_issues"] or "[]"),
        })
    return markets, queue


def normal_rows(directory):
    rows = []
    for item in json.loads((directory / "daily-analysis.json").read_bytes()):
        fixture = item["fixture"]
        for market in MARKETS:
            gate = item["auto_control_by_market"][market]
            rows.append({
                "event": fixture["event_id"], "league": fixture["league"],
                "fixture": fixture, "market": market, "cutoff_trt": dt.datetime.fromisoformat(
                    item["as_of"]).astimezone(TRT).isoformat(),
                "kickoff_trt": dt.datetime.fromisoformat(fixture["kickoff_at"]).astimezone(TRT).isoformat(),
                "live_opens_trt": dt.datetime.fromisoformat(item["live_evidence_starts_at"]).astimezone(TRT).isoformat(),
                **({"form_pilot": item["form_pilot"]["markets"][market]} if item.get("form_pilot") else {}),
                "official_fixture_gate": item["fixture_evidence"]["status"],
                "fixture_evidence": item["fixture_evidence"],
                "production_decision": gate["status"],
                "production_score": item["production_scores"][market],
                "production_issues": gate["issues"], "decision": item["markets"]["markets"][market],
                "production_evidence_status": item.get("production_evidence_status"),
                "production_replay": {
                    **{key: value for key, value in item.get("production_replay", {}).items()
                       if key not in {"inputs", "markets"}},
                    "market": item.get("production_replay", {}).get("markets", {}).get(market),
                },
                "market_values": item["market_values"].get(market),
                "performance_v1": item.get("performance_v1"),
                "saha5": item["venue5_research"],
                "club_form_research": item.get("club_form_research"),
            })
    return rows


def form_queue(archived, daily):
    """Combine work by event, without granting archive-only links acceptance."""
    uses = {event: set(map(tuple, windows)) for event, windows in archived.items()}
    reviewed = {}
    for batch in daily:
        for row in batch["events"]:
            event = row["event_id"]
            uses.setdefault(event, set()).update(
                (link["fixture"], link["side"], link["window"]) for link in row["uses"])
            # Preserve the source review on each dated batch; this index is a worklist.
            reviewed.setdefault(event, set()).add(row["status"])
    return {
        event: {"uses": sorted(windows), "review_statuses": sorted(reviewed.get(event, set())),
                "pending_review": not reviewed.get(event)
                or not reviewed[event] <= {"CROSS_VERIFIED_INPUT", "DE2_DFB_ESPN_FORM_ACCEPTED"}}
        for event, windows in sorted(uses.items())
    }


def resume_form_queue(directory, leagues):
    """Restore pending fixture links. The current pipeline still validates evidence."""
    seal = json.loads((directory / "seal.json").read_bytes())["sha256"]
    raw = (directory / "report.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if seal.get("report.json") != digest:
        raise ValueError("Previous readiness report failed SHA-256 verification")
    report = json.loads(raw)
    if set(report["leagues"]) != set(leagues):
        raise ValueError("Previous readiness report has a different league scope")
    return digest, {event: set(map(tuple, row["uses"]))
                    for event, row in report["form_worklist"].items() if row["pending_review"]}


def audit_form_research(directory, worklist):
    """Attach sealed research locators without admitting them as production evidence."""
    manifest = json.loads((directory / "seal.json").read_bytes())["sha256"]
    raw = (directory / "report.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if manifest.get("report.json") != digest:
        raise ValueError("Form research report failed SHA-256 verification")
    documents = {}
    for name, expected in manifest.items():
        if name == "report.json":
            continue
        if name != f"raw/{expected}.html" or not (directory / name).resolve().is_relative_to(directory.resolve()):
            raise ValueError("Invalid form research raw document locator")
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Form research raw document failed SHA-256 verification: {name}")
        documents[expected] = name
    records = {}
    for item in json.loads(raw)["form_records"]:
        event = item["event"]
        if event not in worklist:
            continue
        if event in records or item["official"]["source"]["sha256"] not in documents:
            raise ValueError(f"Duplicate or unsealed form research record: {event}")
        records[event] = {
            "official": item["official"],
            "research_status": item["status"],
            "evidence_gap": "VERIFIABLE_INDEPENDENT_PRODUCER_LINEAGE_AND_REVIEWED_RAW_PAIR_REQUIRED",
            "uses": worklist[event]["uses"],
            "standard_review_statuses": worklist[event]["review_statuses"],
        }
    return {"report_sha256": digest, "verified_raw_documents": len(documents),
            "matched_worklist_events": len(records), "records": records}


def readiness(markets, leagues, settlement, now):
    """Report only observed gates; a successful collection is not approval."""
    result = {}
    progress = (settlement or {}).get("production_calibration_by_league", {})
    for league in leagues:
        result[league] = {}
        for market in MARKETS:
            rows = [row for row in markets if (row["league"], row["market"]) == (league, market)]
            eligible = [row for row in rows if row["production_score"] == "ELIGIBLE_PRECALIBRATION"
                        or (isinstance(row["production_score"], dict)
                            and row["production_score"]["status"] == "ELIGIBLE_PRECALIBRATION")]
            issues = Counter(issue for row in rows for issue in row["production_issues"])
            pending = sorted({row["live_opens_trt"] for row in rows
                              if dt.datetime.fromisoformat(row["live_opens_trt"]) > now})
            samples = progress.get(league, {}).get(market, {}).get("eligible_samples")
            result[league][market] = {
                "status": "BEKLIYOR" if not rows or pending else "ENGELLI",
                "covered_markets": len(rows), "decision_counts": Counter(
                    row["production_decision"] for row in rows),
                "fixture_verified": sum(row["official_fixture_gate"] == "FIXTURE_CROSS_VERIFIED"
                                        for row in rows),
                "eligible_precalibration_observations": len(eligible),
                "blockers": issues, "next_live_evidence_window_trt": pending[0] if pending else None,
                "settled_joint_samples": samples, "training_target": 30,
                "independent_test_target": 100, "completed_trt_weeks_target": 8,
                "frozen_test_status": "NOT_EVALUATED",
                "scheduled_daily_verification": "NOT_EVALUATED",
                "scheduled_weekly_verification": "NOT_EVALUATED",
                "approved_registry_rehearsal": "NOT_EVALUATED",
            }
    return result


def main(mode):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--league", choices=(*APPROVED_LEAGUES, "all"), action="append")
    parser.add_argument("--from-trt", type=dt.date.fromisoformat)
    parser.add_argument("--through-trt", type=dt.date.fromisoformat)
    if mode == "batch":
        parser.add_argument("archives", type=Path, nargs="+")
    else:
        for flag in ("cache", "historical-facts"):
            parser.add_argument(f"--{flag}", type=Path, required=True)
        for flag in ("domestic-packs", "weekly-scoreboards", "prior-form-reviews", "prior-settlements", "prior-pregame"):
            parser.add_argument(f"--{flag}", type=Path)
        parser.add_argument("--de2-form-pilot", type=Path)
        parser.add_argument("--official-calendar-package", type=Path, action="append", default=[])
    parser.add_argument("--auto-official", action="store_true")
    parser.add_argument("--form-research-archive", type=Path, action="append", default=[])
    parser.add_argument("--resume-report", type=Path, action="append", default=[])
    parser.add_argument("--form-history-export", type=Path, action="append", default=[])
    for flag in ("packs", "settlement-archive", "official"):
        parser.add_argument(f"--{flag}", type=Path)
    args = parser.parse_args()
    now = dt.datetime.now(TRT)
    start = args.from_trt or (now.date() if mode == "run" else dt.date.min)
    end = args.through_trt or ((now + dt.timedelta(hours=96)).date() if mode == "run" else dt.date.max)
    if end < start or (mode == "run" and (start < now.date() or end > (now + dt.timedelta(hours=96)).date())):
        parser.error("Choose a valid date range within the live research horizon")
    leagues = tuple(APPROVED_LEAGUES) if "all" in (args.league or []) else tuple(args.league or ["de.2"])
    args.output.mkdir(parents=True, exist_ok=False)
    rows, errors, queue, runs, form_batches = {}, [], {}, [], []
    if mode == "batch":
        for directory in args.archives:
            markets, links = archive_rows(directory)
            for row in markets:
                if row["league"] in leagues and start <= dt.datetime.fromisoformat(row["kickoff_trt"]).date() <= end:
                    key = row["league"], row["event"], row["market"]
                    if key not in rows or row["cutoff_trt"] > rows[key]["cutoff_trt"]:
                        rows[key] = row
                    elif row["cutoff_trt"] == rows[key]["cutoff_trt"] and row != rows[key]:
                        raise ValueError(f"Conflicting market exports at the same cutoff: {key}")
            for event, windows in links.items():
                queue.setdefault(event, set()).update(windows)
    else:
        for day in utc_days(start, end):
            output = args.output / str(day)
            command = [sys.executable, str(ROOT / "run_ex_prospective_pipeline.py"),
                       "--daily-capture", str(day), "--output-dir", str(output.resolve()), "--pup", "--frozen-v1-research"]
            for league in leagues:
                command.extend(["--league", league])
            for flag in ("cache", "historical-facts", "domestic-packs", "weekly-scoreboards",
                         "prior-form-reviews", "prior-settlements", "prior-pregame"):
                path = getattr(args, flag.replace("-", "_"))
                if path:
                    command.extend([f"--{flag}", str(path.resolve())])
            if args.de2_form_pilot:
                command.extend(["--de2-form-pilot", str(args.de2_form_pilot.resolve())])
            calendars = list(args.official_calendar_package)
            if "de.2" in leagues:
                calendars.extend(path.parent for path in sorted(ROOT.glob(DFB_PACKAGE_PATTERN)))
            for package in dict.fromkeys(p.resolve() for p in calendars):
                command.extend(["--official-calendar-package", str(package.resolve())])
            with (args.output / f"{day}.log").open("w") as log:
                result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=log)
            if result.returncode:
                errors.append({"utc_date": str(day), "returncode": result.returncode, "log": log.name})
                continue
            runs.append({**json.loads((output / "report.json").read_bytes()), "utc_date": str(day)})
            capture = json.loads((output / "capture.json").read_bytes())
            for league, board in capture["reports"].items():
                errors.extend({"utc_date": str(day), "league": league, **item}
                              for item in board["errors"])
            errors.extend({"utc_date": str(day), **item} for item in capture["errors"])
            intake = json.loads((output / "calendar-intake.json").read_bytes())
            runs[-1]["official_calendar_intake"] = intake
            errors.extend({"utc_date": str(day), "stage": "official_calendar_intake", **item}
                          for item in intake["errors"])
            form_batches.append(json.loads((output / "form-evidence-batch.json").read_bytes()))
            for row in normal_rows(output):
                if start <= dt.datetime.fromisoformat(row["kickoff_trt"]).date() <= end:
                    rows[row["league"], row["event"], row["market"]] = row
    settlement = None
    if args.packs:
        target = args.output / "settlement"
        command = [sys.executable, str(ROOT / "run_ex_prospective_pipeline.py"),
                   "--cache", str((getattr(args, "cache", None) or args.output / "cache").resolve()),
                   "--output-dir", str(target.resolve()), "--packs", str(args.packs.resolve())]
        for league in leagues:
            command.extend(["--league", league])
        if args.settlement_archive:
            command.extend(["--prior-settlements", str(args.settlement_archive.resolve())])
        if args.auto_official:
            command.append("--auto-official")
        if args.official:
            command.extend(["--official", str(args.official.resolve())])
        with (args.output / "settlement.log").open("w") as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=log)
        if result.returncode:
            errors.append({"stage": "settlement", "returncode": result.returncode, "log": "settlement.log"})
        else:
            settlement = json.loads((target / "report.json").read_bytes())
    fixtures = {row["event"] for row in rows.values()}
    queue = {event: {window for window in windows if window[0] in fixtures}
             for event, windows in queue.items() if any(window[0] in fixtures for window in windows)}
    for export in args.form_history_export:
        historical_rows, history = archive_rows(export)
        selected = {row["event"] for row in historical_rows if row["league"] in leagues}
        for event, windows in history.items():
            relevant = {link for link in windows if link[0] in selected}
            if relevant:
                queue.setdefault(event, set()).update(relevant)
    resumed = []
    for previous in args.resume_report:
        digest, pending = resume_form_queue(previous, leagues)
        resumed.append({"report_sha256": digest, "pending_form_events": len(pending)})
        for event, links in pending.items():
            queue.setdefault(event, set()).update(links)
    progress = (settlement or {}).get("production_calibration_progress", {})
    calibration = {}
    for market in MARKETS:
        total = progress.get(market, {}).get("eligible_samples")
        calibration[market] = {
            "settled_joint_samples_in_input_scope": total,
            "training_target": 30,
            "training_shortfall_before_freeze": max(0, 30 - total) if total is not None else None,
            "frozen_candidate_test_samples": None, "test_target": 100,
            "frozen_candidate_completed_trt_weeks": None, "week_target": 8,
        }
    worklist = form_queue(queue, form_batches)
    research_audits = []
    for archive in args.form_research_archive:
        try:
            research_audits.append(audit_form_research(archive, worklist))
        except (OSError, ValueError, KeyError) as error:
            errors.append({"stage": "form_research_archive", "archive": str(archive), "error": str(error)})
    report = {
        "mode": mode, "audit_started_trt": now.isoformat(), "leagues": leagues,
        "trt_dates": [args.from_trt.isoformat() if args.from_trt else (str(start) if mode == "run" else None),
                      args.through_trt.isoformat() if args.through_trt else (str(end) if mode == "run" else None)],
        "fixtures": len(fixtures), "markets": len(rows),
        "decisions": Counter(row["production_decision"] for row in rows.values()),
        "blockers": Counter(issue for row in rows.values() for issue in row["production_issues"]),
        "resumed_reports": resumed,
        "archive_form_queue": {event: sorted(links) for event, links in queue.items()},
        "form_worklist": worklist, "form_research_audits": research_audits, "daily_form_evidence": form_batches, "market_rows": list(rows.values()), "errors": errors, "daily_runs": runs,
        "verified_fixture_count": len({row["event"] for row in rows.values()
                                       if row["official_fixture_gate"] == "FIXTURE_CROSS_VERIFIED"}),
        "execution_status": ("PARTIAL" if errors and (runs or rows or settlement)
                             else "FAILED" if errors else "COMPLETED"),
        "readiness_by_league_market": readiness(list(rows.values()), leagues, settlement, now),
        "settlement": settlement, "calibration_progress": calibration,
        "calibration_status": "NO_FROZEN_TEST_EVALUATED",
    }
    raw = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    (args.output / "report.json").write_bytes(raw)
    audit_files = sorted(path for path in args.output.rglob("*") if path.is_file()
                         and path.suffix in {".json", ".jsonl", ".log"}
                         and "cache" not in path.relative_to(args.output).parts)
    (args.output / "seal.json").write_text(json.dumps({"sha256": {
        path.relative_to(args.output).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in audit_files}}, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("fixtures", "markets", "decisions", "errors")}))
    return bool(errors)
