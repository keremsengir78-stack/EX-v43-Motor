"""Collect only newly completed scores for the sealed V1 cohort."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from time import sleep

from ex_daily_official import league_reviews
from ex_history_archive import HistoryArchive, atomic_write, paced_download, utc
from ex_leagues import APPROVED_LEAGUES
from ex_retrospective import observed_season
from research.performance_v1_approval import paired_outcomes, sealed_predictions
from ex_production_calibration_samples import whole_second
from research.prematch_evidence_review import sealed_file
from run_ex_prospective_pipeline import archive_history, jsonl, settle


def main(argv=None, *, research_fixtures=()):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("settlement_packs", type=Path)
    parser.add_argument("--addition", type=Path, action="append", default=[])
    parser.add_argument("--official", type=Path)
    parser.add_argument("--auto-official", action="store_true")
    args = parser.parse_args(argv)
    clock = lambda: datetime.now(timezone.utc)
    now = clock()
    preds = sealed_predictions(args.original, args.addition, now)
    metadata = {}
    for path in (args.original, *args.addition):
        for row in sealed_file(path, "report.json")["fixtures"]:
            metadata.setdefault(row["event_id"], row["names"])
    by_event = {}
    for (event, _), pred in preds.items():
        old = by_event.get(event)
        if old is None or utc(pred["sealed_at"]) < utc(old["sealed_at"]):
            by_event[event] = pred
    for row in research_fixtures:
        event = row["event_id"]
        if event not in by_event:
            by_event[event] = dict(kickoff_at=row["kickoff_at"], teams=row["teams"],
                                   competition=row["league"], sealed_at=row["sealed_at"])
            metadata[event] = row["names"]
    verified, conflicts = {}, set()
    archive_history(args.settlement_packs, [], now, verified_outcomes=verified, conflicts=conflicts)
    pending = []
    due = []
    for event, pred in sorted(by_event.items(), key=lambda pair: (pair[1]["kickoff_at"], pair[0])):
        kickoff = utc(pred["kickoff_at"])
        prior = verified.get(event)
        if event in conflicts or (prior and
                (prior[1]["teams"], prior[1]["league"], utc(prior[1]["kickoff"])) !=
                (pred["teams"], pred["competition"], kickoff)):
            pending.append({"event_id":event,"reason":"ARCHIVED_RESULT_IDENTITY_CONFLICT"})
            continue
        if prior:
            continue
        if kickoff + timedelta(minutes=90) > now:
            pending.append({"event_id":event,"kickoff":pred["kickoff_at"],"reason":"AWAITING_FULL_TIME"})
            continue
        league = pred["competition"]
        season, _ = observed_season(APPROVED_LEAGUES[league][1], kickoff, None)
        due.append(dict(event_id=event, kickoff=pred["kickoff_at"], teams=pred["teams"],
                        league=league, season=season, names=metadata[event],
                        forecast_at=pred["sealed_at"], sealed_at=pred["sealed_at"],
                        kind="PREMATCH_TRACKED_FIXTURE"))
    new, provisional, errors = [], [], []
    requests = 0
    pack = None
    if due and (args.official or args.auto_official):
        candidate = args.settlement_packs / ("v1-" + now.strftime("%Y%m%dT%H%M%S%fZ"))
        cache = candidate / "settlement-cache"
        fetch = paced_download(.75)
        archive = HistoryArchive(cache, len(due), fetch=fetch)
        official = json.loads(args.official.read_bytes()) if args.official else []
        if args.auto_official:
            extra, errors = league_reviews(due, HistoryArchive(cache, 32, fetch=fetch))
            known = {(r["league"],r["date"],r["home"],r["away"]) for r in official}
            official.extend(r for r in extra if (r["league"],r["date"],r["home"],r["away"]) not in known)
        new, provisional, waiting = settle(due, archive, None, official, expected_kind="PREMATCH_TRACKED_FIXTURE")
        pending.extend(waiting)
        requests = archive.requests
        if new:
            pack = candidate
            (pack / "settlement").mkdir(exist_ok=True, parents=True)
            atomic_write(pack / "settlement" / "tracked-verified-outcomes.jsonl", jsonl(new))
            atomic_write(pack / "receipt.json", (json.dumps({
                "kind":"LOCAL_VERIFIED_V1_SETTLEMENT", "created_at":clock().isoformat()})+"\n").encode())
            # Canonical sample times round forward. Wait until the new local receipt
            # is eligible at a real cutoff so first-run and replay counts agree.
            receipt = utc(json.loads((pack / "receipt.json").read_bytes())["created_at"])
            wait = (whole_second(receipt) - clock()).total_seconds()
            if wait >= 0:
                sleep(wait + .001)
            archive_history(args.settlement_packs, [], clock(), verified_outcomes=verified, conflicts=conflicts)
    else:
        pending.extend({"event_id":r["event_id"],"reason":"OFFICIAL_REVIEW_REQUIRED"} for r in due)
    paired = paired_outcomes(preds,verified,clock())
    print(json.dumps(dict(cutoff=now.isoformat(), sealed_fixtures=len(by_event),
        due_for_score_review=len(due), verified_fixtures=len({p["fixture_id"] for p in paired}),
        paired_markets=len(paired), primary_requests=requests, new_verified=len(new),
        provisional=len(provisional), official_errors=errors, pending=pending,
        settlement_pack=str(pack) if pack else None),indent=2))


if __name__ == "__main__":
    main()
