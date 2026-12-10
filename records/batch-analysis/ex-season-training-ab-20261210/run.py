"""Audit season-to-date evidence without writing to any production ledger."""
import csv
from collections import Counter, defaultdict
from datetime import timedelta
import hashlib
import json
from pathlib import Path
import sys

from ex_decision import MARKETS
from ex_history_archive import utc
from ex_leagues import APPROVED_LEAGUES, season_bounds
from ex_production_calibration_samples import MODEL_VERSION
from ex_rolling_scoreboards import scoreboard_facts
from research.training_archive_window import TRT, audit, git
from run_ex_prospective_pipeline import archive_history, portable_facts

archive, weekly, historical, output = map(Path, sys.argv[1:5])
cutoff = utc(sys.argv[5])
today = cutoff.astimezone(TRT).date()
starts = {league: season_bounds(league, today)[0] for league in APPROVED_LEAGUES}
leagues = {data[1]: league for league, data in APPROVED_LEAGUES.items()}
refs = ("HEAD", "origin/ex-evidence-archive")
git_objects = []
for ref in refs:
    for entry in git("ls-tree", "-r", ref).decode().splitlines():
        header, path = entry.split("\t", 1)
        if path.endswith("/daily-analysis.json"):
            git_objects.append(f"{header.split()[2]} {path}")
original = audit(archive, min(starts.values()), today + timedelta(days=1), cutoff,
                 git_objects=git_objects)
outcomes, outcome_conflicts, board_conflicts = {}, set(), set()
archive_history(archive / "result", [], cutoff, verified_outcomes=outcomes, conflicts=outcome_conflicts)
boards = scoreboard_facts(weekly, cutoff, conflicts=board_conflicts)
facts = portable_facts(historical)
events, identities = defaultdict(set), defaultdict(set)


def add(league, event, kickoff, teams, kind, score=None):
    if league in starts and starts[league] <= kickoff.astimezone(TRT).date() and kickoff < cutoff:
        key = league, event
        events[key].add(kind)
        identities[key].add((kickoff.isoformat(), teams["home"], teams["away"]))
        if score is not None:
            scores[key].add(tuple(score))


scores = defaultdict(set)
for fact in [*facts, *boards]:
    if (fact.get("score") is not None and fact.get("finished") is not None
            and fact["finished"] < cutoff and fact["captured_at"] < cutoff):
        add(leagues.get(fact["competition"]), fact["event_id"], fact["kickoff"],
            fact["teams"], "provider_full_time", fact["score"])
for _, row, _ in outcomes.values():
    if row["event_id"] not in outcome_conflicts:
        add(row["league"], row["event_id"], utc(row["kickoff"]), row["teams"], "official", row["score"])
admitted = {(r["competition"], r["fixture_id"], r["market"]) for r in original["accepted_samples"]
            if starts[r["competition"]] <= utc(r["kickoff_at"]).astimezone(TRT).date()}
seen, complete, dated, decision_rows = set(), set(), set(), set()
component_counts = defaultdict(Counter)
for source in original["sources"]:
    label = source["source"]
    if label.startswith("git:"):
        raw = git("cat-file", "blob", label.split(":", 2)[1])
    else:
        raw = (archive / label).read_bytes()
    for row in json.loads(raw):
        fixture = row.get("fixture") or {}
        league = fixture.get("league")
        if league not in starts or not (fixture.get("kickoff_at") and row.get("as_of")):
            continue
        kickoff, observed = utc(fixture["kickoff_at"]), utc(row["as_of"])
        if not (starts[league] <= kickoff.astimezone(TRT).date() and kickoff < cutoff):
            continue
        event = (league, fixture["event_id"])
        if event not in events:
            continue
        decision_rows.add(event)
        if not kickoff - timedelta(hours=48) <= observed < kickoff:
            continue
        if row.get("production_score_model_version") != MODEL_VERSION:
            continue
        for market in MARKETS:
            status = row.get("production_evidence_status", {}).get("components", {}).get(market, {})
            key = (*event, market)
            if (key, status.get("status")) not in seen:
                seen.add((key, status.get("status")))
                component_counts[(league, market)][status.get("status") or "ABSENT"] += 1
            replay = row.get("production_replay") or {}
            if replay.get("markets", {}).get(market, {}).get("status") == "PASSED":
                dated.add(key)
            if (row.get("production_scores") or {}).get(market, {}).get("status") == "ELIGIBLE_PRECALIBRATION":
                complete.add(key)

historical_review = sorted(complete.union(dated) - admitted)
if historical_review:
    raise SystemExit(f"Manual primary-source review required for {historical_review}")
by_league = {}
with (output / "match-markets.csv").open("w", newline="") as handle:
    writer = csv.writer(handle, lineterminator=chr(10))
    writer.writerow(("competition", "event_id", "kickoff_utc", "home_id", "away_id", "market",
                     "official_normal_time_verified", "A", "B", "first_gap"))
    for league, start in starts.items():
        keys = sorted(key for key in events if key[0] == league)
        conflicts = {key for key in keys if len(identities[key]) > 1 or len(scores[key]) > 1}
        usable = [key for key in keys if key not in conflicts]
        by_league[league] = {
            "season": str(start.year) if league == "no.1" else f"{start.year}/{start.year + 1}",
            "registry_start": str(start),
            "first_completed_in_archive": min((next(iter(identities[k]))[0] for k in usable), default=None),
            "unique_completed_in_archive": len(keys),
            "identity_or_score_conflicts": len(conflicts),
            "verified_official_normal_time": sum("official" in events[k] for k in usable),
            "with_any_daily_record": sum(k in decision_rows for k in usable),
            "with_all_components_replayable": len({k[:2] for k in dated if k[:2] in usable}),
            "markets": {},
        }
        for market in MARKETS:
            a = sum((*key, market) in admitted for key in keys)
            by_league[league]["markets"][market] = {
                "A": a, "B": a, "historical_added": 0, "A_remaining": max(0, 30 - a),
                "B_remaining": max(0, 30 - a), "archived_component_statuses": component_counts[(league, market)],
            }
        for key in keys:
            for market in MARKETS:
                accepted = (*key, market) in admitted
                stamp, home, away = sorted(identities[key])[0]
                gap = ("" if accepted else "IDENTITY_OR_SCORE_CONFLICT" if key in conflicts else
                       "PREMATCH_COMPONENTS_AND_PUBLICATION_CHAIN_UNPROVEN")
                writer.writerow((*key, stamp, home, away, market,
                                 key not in conflicts and "official" in events[key], accepted, accepted, gap))

report = {
    "audit_cutoff_utc": cutoff.isoformat(), "audit_cutoff_trt": cutoff.astimezone(TRT).isoformat(),
    "model": MODEL_VERSION, "application_commit": git("rev-parse", "HEAD").decode().strip(),
    "evidence_commit": git("rev-parse", "origin/ex-evidence-archive").decode().strip(),
    "daily_files": original["unique_daily_files"], "source_daily_manifest": original["sources"],
    "result_receipts": original["restored_result_receipts"], "daily_parse_errors": original["parse_errors"],
    "official_conflicts": sorted(outcome_conflicts), "weekly_board_conflicts": sorted(board_conflicts),
    "historical_facts_sha256": hashlib.sha256(historical.read_bytes()).hexdigest(),
    "scope": "ARCHIVED_SEASON_TO_DATE_PARTIAL_INVENTORY",
    "by_league": by_league,
}
(output / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
