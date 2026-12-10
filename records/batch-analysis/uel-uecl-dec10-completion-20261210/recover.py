import csv, gzip, hashlib, json, sys
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ex_history_archive import utc
from ex_history_sources import teams
from ex_performance_v1 import DOMESTIC, EUROPE, SUPPORT
from research.short_form_challenger import forecast_short
from run_ex_prospective_pipeline import portable_facts

old, recovered, facts_path, output, extra = map(Path, sys.argv[1:])
prior_daily = {r["fixture"]["event_id"]:r for r in json.loads((old/"2026-12-10/daily-analysis.json").read_bytes())}
prior_short = {r["event_id"]:r for r in json.loads((old/"short-form-challenger.json").read_bytes())["fixtures"]}
facts = {r["event_id"]:r for r in portable_facts(facts_path)}
candidates, sources, conflicts = {}, defaultdict(list), set()
excluded = defaultdict(int)
cutoff = datetime.now(UTC)
def key(r):
    return r["competition"], r["teams"], r["kickoff"], r["score"]

def add(raw, meta):
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == meta["sha256"]
    stamp = utc(meta["observed"])
    assert stamp < cutoff
    payload = json.loads(raw)
    if payload.get("team",{}).get("id") != meta["club"] or payload.get("requestedSeason",{}).get("year") != meta["year"]:
        excluded["schedule_team_or_season"] += 1
        return
    for event in payload.get("events", []):
        try:
            slug = event["league"]["slug"]
            if slug not in EUROPE and slug not in DOMESTIC and slug not in SUPPORT:
                excluded["competition_outside_existing_short_form_scope"] += 1
                continue
            match, = event["competitions"]
            ev = event["id"]
            kick = utc(event["date"])
            oriented = teams(match)
            statuses = match["status"]["type"]
            if (not event.get("timeValid") or match["id"] != ev or utc(match["date"]) != kick
                    or meta["club"] not in oriented.values() or len(set(oriented.values())) != 2
                    or event["season"]["year"] != meta["year"]):
                excluded["event_identity_or_season"] += 1
                continue
            if (statuses["name"] != "STATUS_FULL_TIME" or statuses["completed"] is not True
                    or stamp <= kick + timedelta(minutes=90)):
                excluded["not_finished_regulation_at_capture"] += 1
                continue
            values = {side["homeAway"]:side["score"]["value"] for side in match["competitors"]}
            score = values["home"], values["away"]
            if any(type(n) not in (int,float) or not 0 <= n <= 30 or n != int(n) for n in score):
                excluded["invalid_score"] += 1
                continue
            row = {"event_id":ev,"competition":slug,"kickoff":kick,"teams":oriented,
                   "season":meta["year"],"score":tuple(map(int,score)),"finished":stamp,"captured_at":stamp,
                   "source_sha256":digest,"evidence_scope":"ESPN_SCOREBOARD_RESEARCH"}
            if ((ev in candidates and key(candidates[ev])!=key(row))
                    or (ev in facts and facts[ev]["score"] is not None and key(facts[ev])!=key(row))):
                conflicts.add(ev)
                continue
            if ev not in candidates or stamp < candidates[ev]["captured_at"]:
                candidates[ev]=row
            sources[ev].append({k:meta[k] for k in ("url","club","year","sha256","observed")})
        except (ValueError,KeyError,TypeError):
            excluded["unusable_event"] += 1

for name in ("manifest.json","all-manifest.json"):
    for meta in json.loads((recovered/name).read_bytes()):
        if meta.get("archive_blob"):
            add(gzip.decompress((recovered/meta["archive_blob"]).read_bytes()),meta)
for meta in json.loads(extra.read_bytes()) if extra.is_file() else []:
    if meta.get("sha256"):
        add((extra.parent/meta["file"]).read_bytes(),meta)
new = {e:r for e,r in candidates.items() if e not in conflicts and (e not in facts or facts[e]["score"] is None)}
facts.update(new)
targets=[]
for key_event in prior_daily:
    prior=prior_short[key_event]
    f=prior_daily[key_event]["fixture"]
    kickoff=utc(f["kickoff_at"])
    if not prior.get("markets") and cutoff<kickoff:
        targets.append({"event_id":key_event,"competition":"uefa.europa" if f["league"]=="UEL" else "uefa.europa.conf",
                        "teams":f["team_ids"],"kickoff":kickoff,"as_of":cutoff})
rows={}
for target, sample in forecast_short(list(facts.values()),targets):
    if sample.get("markets"):
        assert abs(sum(sample["markets"][m] for m in ("MS1","MS2"))+sample["draw"]-1)<1e-9
    ids={e for group in sample.get("sample_ids",{}).values() for e in group}
    rows[target["event_id"]]={**sample,"new_source_event_ids":sorted(ids&new.keys())}
output.write_text(json.dumps({"cutoff":cutoff.isoformat(),"new_research_facts":len(new),"excluded":excluded,
    "potential_conflicts":sorted(conflicts),"rows":rows,
    "sample_sources":{e:sources[e] for e in sorted({e for r in rows.values() for e in r["new_source_event_ids"]})}},
    ensure_ascii=False,indent=2)+"\n")
