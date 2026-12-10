"""Read-only audit of original production scores within an explicit TRT interval."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

from ex_decision import MARKETS
from ex_history_archive import utc
from ex_leagues import APPROVED_LEAGUES
from ex_production_calibration_samples import MODEL_VERSION, production_score_status, settled_production_samples
from run_ex_prospective_pipeline import archive_history

TRT = ZoneInfo("Europe/Istanbul")


def git(*args):
    return subprocess.check_output(["git", *args])


def audit(archive, start, end, cutoff, *, git_objects=None):
    verified, conflicts = {}, set()
    archive_history(archive / "result", [], cutoff, verified_outcomes=verified, conflicts=conflicts)
    admitted = [r for r in settled_production_samples(archive / "pred",
                [item[1] for item in verified.values()], cutoff)
                if start <= utc(r["kickoff_at"]).astimezone(TRT).date() < end]
    production, fixtures, verified_fixtures, seen = {}, {}, set(), set()
    counts, reports, errors = {}, [], []
    local = sorted((archive / "pred").glob("*/forecasts/daily-analysis.json"))
    local += sorted((archive / "pred").glob("*/daily-analysis.json"))
    documents = [(str(path.relative_to(archive)), path.read_bytes()) for path in local]
    packed_artifacts = {path.parent.parent.name if path.parent.name == "forecasts" else path.parent.name
                        for path in local}
    if git_objects is None:
        git_objects = git("rev-list", "--objects", "--all").decode().splitlines()
    for line in git_objects:
        sha, _, path = line.partition(" ")
        if path.endswith("/daily-analysis.json"):
            documents.append((f"git:{sha}:{path}", git("cat-file", "blob", sha)))
    for name, raw in documents:
        digest = hashlib.sha256(raw).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        try:
            rows = json.loads(raw)
            if not isinstance(rows, list):
                raise ValueError("Expected daily rows")
        except (ValueError, UnicodeError) as exc:
            errors.append({"source": name, "reason": str(exc)})
            continue
        found = 0
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("fixture"), dict):
                errors.append({"source": name, "reason": "Unknown daily fixture format"})
                continue
            fixture = row["fixture"]
            league = fixture.get("league")
            try:
                kickoff = utc(fixture["kickoff_at"])
                day = kickoff.astimezone(TRT).date()
                event = fixture["event_id"]
            except (ValueError, KeyError, TypeError, AttributeError):
                errors.append({"source": name, "reason": "Incomplete fixture identity"})
                continue
            if league not in APPROVED_LEAGUES or not start <= day < end:
                continue
            found += 1
            identity = (league, event)
            fixtures[identity] = day.isoformat()
            result = verified.get(event)
            if (result and result[1]["league"] == league and utc(result[1]["kickoff"]) == kickoff
                    and result[1]["teams"] == fixture.get("team_ids")):
                verified_fixtures.add(identity)
            for market in MARKETS:
                score = row.get("markets", {}).get("markets", {}).get(market, {})
                gate = row.get("auto_control_by_market", {}).get(market, {})
                status = production_score_status(score, gate)["status"]
                reason = ("UNRECOGNIZED_PRODUCTION_VERSION" if row.get("production_score_model_version") != MODEL_VERSION
                          else "PRODUCTION_SCORE_CANDIDATE" if status == "ELIGIBLE_PRECALIBRATION"
                          else "PRODUCTION_PRECONDITIONS_INCOMPLETE")
                if reason == "PRODUCTION_SCORE_CANDIDATE":
                    production.setdefault((league, event, market), set()).add(name)
                counts.setdefault((league, market), Counter())[reason] += 1
        reports.append({"source": name, "sha256": digest, "in_window_rows": found})
    admitted_keys = {(r["competition"], r["fixture_id"], r["market"]) for r in admitted}
    pending = [dict(league=l, event_id=e, market=m, sources=sorted(sources))
               for (l, e, m), sources in sorted(production.items()) if (l, e, m) not in admitted_keys]
    return {
        "scope": "ORIGINAL_PRODUCTION_ONLY", "start_trt_inclusive": str(start), "end_trt_exclusive": str(end),
        "as_of_utc": cutoff.isoformat(), "unique_daily_files": len(seen),
        "restored_forecast_packs_with_daily_files": len(packed_artifacts),
        "restored_result_receipts": len(list((archive / "result").glob("*/receipt.json"))),
        "verified_result_conflicts": sorted(conflicts),
        "unique_fixtures_in_daily_files": len(fixtures), "officially_matched_fixtures": len(verified_fixtures),
        "score_candidates_without_admission": pending, "accepted_samples": admitted, "parse_errors": errors,
        "by_league": {league: {"fixtures": sum(l == league for l, _ in fixtures),
            "verified_fixtures": sum(l == league for l, _ in verified_fixtures),
            "training": {market: sum(r["competition"] == league and r["market"] == market for r in admitted)
                         for market in MARKETS},
            "decision_rows": {market: counts.get((league, market), {}) for market in MARKETS}}
            for league in APPROVED_LEAGUES},
        "sources": reports,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--start-trt", type=date.fromisoformat, required=True)
    cli.add_argument("--end-trt", type=date.fromisoformat, required=True)
    cli.add_argument("--as-of", type=utc, required=True)
    args = cli.parse_args()
    if not args.start_trt < args.end_trt <= args.as_of.astimezone(TRT).date():
        cli.error("Use a completed TRT date interval")
    if not all((args.archive / name).is_dir() for name in ("pred", "result")):
        cli.error("The restored forecast and result directories are required")
    report = audit(args.archive, args.start_trt, args.end_trt, args.as_of)
    args.output.mkdir(parents=True, exist_ok=False)
    raw = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    (args.output / "report.json").write_bytes(raw)
    (args.output / "seal.json").write_text(json.dumps({"as_of": args.as_of.isoformat(),
        "sha256": {"report.json": hashlib.sha256(raw).hexdigest()}}, indent=2) + "\n")


if __name__ == "__main__":
    main()
