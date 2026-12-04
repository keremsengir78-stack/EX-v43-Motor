import csv
import datetime as dt
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

from ex_batch_evidence import APPROVED_FORM_OBSERVATIONS
from ex_history_archive import utc
from research.prematch_evidence_review import sealed_file

archive, output = map(Path, sys.argv[1:])
r = sealed_file(archive, "report.json")
cutoff = dt.datetime.now(dt.timezone.utc)
groups = defaultdict(list)
for event, data in r["fixtures"].items():
    row = data["row"]
    market = data["markets"].get("2.5_UST", {})
    if market.get("odds") and cutoff < utc(row["kickoff"]):
        groups[row["league"]].append((event, data, market))

def form_ids(data):
    return {j["event_id"] for side in data["form_evidence"].values()
            for events in side["windows"].values() for j in events}

def gates(data, market):
    issues = set(market["decision"]["issues"])
    return dict(fixture=data["official_fixture"]["status"] == "FIXTURE_CROSS_VERIFIED",
                independent_form="ingestion:blocked" not in issues and "second_source:unverified" not in issues,
                context="context:unverified" not in issues,
                components=market["production_score"]["status"] == "ELIGIBLE_PRECALIBRATION")

rank = {}
for league, matches in groups.items():
    rank[league] = dict(price_matches=len(matches),
                        archived_live_window=sum(data["live_window"] for _, data, _ in matches),
                        archived_live_full_model=sum(data["live_window"] and market["model"]=="PERFORMANCE-V1"
                                                     for _, data, market in matches),
                        eligible_production=sum(market["production_score"]["status"]=="ELIGIBLE_PRECALIBRATION"
                                                for _, _, market in matches))
league = max(rank, key=lambda l: (rank[l]["eligible_production"],rank[l]["archived_live_full_model"]))
assert league == "de.2"
sources=json.loads((output/"sources.json").read_bytes())
events=[]
for key,data,market in groups[league]:
    history=form_ids(data)
    row=data["row"]
    events.append(dict(event_id=key, kickoff_trt=row["kickoff_trt"], teams=row["names"],
        gates=gates(data,market), form_events=len(history),
        events_with_registered_review_inputs=len(history & APPROVED_FORM_OBSERVATIONS.keys()),
        archived_price=market["odds"], research_probability=market["probability"],
        first_blocker="fixture_sources:unverified", score=None, ex_final=False,
        official_locator="https://datencenter.dfb.de/datencenter/2-bundesliga/2026-2027/14"))
summary=dict(cutoff_trt=cutoff.astimezone(ZoneInfo("Europe/Istanbul")).isoformat(),
    input_commit="9f3f502c", league=league, grouped=rank, fixtures=events,
    unique_form_events=len(set().union(*(form_ids(x) for _,x,_ in groups[league]))),
    source_attempts=sources, new_accepted_documents=0, production_eligible=0,
    new_prematch_production_seals=0, matched_calibration_samples=0, ex_final=0,
    nearest_event="401885032", nearest_reason="official club schedule on both sides plus home context lead; raw origin and context not admitted")
(output/"report.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n")
with (output/"matches.csv").open("w",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["event","TRT","home","away","archived_price","unique_form_events","first_blocker","production_score","FINAL"])
    for x in events:
        w.writerow([x["event_id"],x["kickoff_trt"],x["teams"]["home"],x["teams"]["away"],
                    x["archived_price"][0]["decimal_odds"],x["form_events"],x["first_blocker"],None,False])
paths=[output/n for n in ("run.py","report.json","matches.csv","sources.json")]
(output/"seal.json").write_text(json.dumps(dict(kind="pilot_audit",sha256={
    p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+"\n")
print(summary["league"],summary["unique_form_events"])
for x in events:print(x["teams"],x["archived_price"][0]["decimal_odds"],x["form_events"],x["events_with_registered_review_inputs"],x["gates"])
