"""Run existing PUP and reviewed DFB match identity checks on fresh raw captures."""
from pathlib import Path
from datetime import timedelta
import json, sys
from ex_history_archive import HistoryArchive, utc
from ex_daily_selection import daily_selection, verified_fixture_ids
from ex_daily_research import corroborated_fixture
from ex_official_calendar_intake import CalendarIntake

live, cache, out = map(Path,sys.argv[1:])
store=HistoryArchive(cache,0)
intake=CalendarIntake([Path("evidence/dfb-2026-27-matchday-15")])
pup,dfb=[],[]
for folder in sorted(live.iterdir()):
    if not (folder/"capture.json").exists() or not (folder/"daily-analysis.json").exists():
        continue
    capture=json.loads((folder/"capture.json").read_bytes())
    records=json.loads((folder/"daily-analysis.json").read_bytes())
    cutoff=max((utc(r["as_of"]) for r in records),default=None)
    if cutoff is None:
        continue
    ids=verified_fixture_ids(capture,store,cutoff,horizon=timedelta(hours=96))
    pup.extend(daily_selection(records,ids,pup_requested=True)["pup"])
    board=(capture["reports"].get("de.2") or {}).get("board")
    if not board:
        continue
    raw,_=store._load(board,board["url"])
    events=json.loads(raw)["events"]
    for r in records:
        f=r["fixture"]
        if f["league"]=="de.2" and intake.unique_provider_event(f,events):
            m=corroborated_fixture(f,board,utc(r["as_of"]),calendar_intake=intake)
            dfb.append({"event":f["event_id"],"cutoff":r["as_of"],**m})
(out/"pup.json").write_text(json.dumps(pup,ensure_ascii=False,indent=2)+"\n")
(out/"dfb-fixture-replay.json").write_text(json.dumps(dfb,ensure_ascii=False,indent=2)+"\n")
print(len(pup),sum(x["status"]=="FIXTURE_CROSS_VERIFIED" for x in dfb))
