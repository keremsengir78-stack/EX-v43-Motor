import json,sys
from pathlib import Path
from datetime import datetime,UTC
from ex_production_calibration_samples import settled_production_samples
from run_ex_prospective_pipeline import read_forecast_pack,settle,jsonl,archive_history
from ex_history_archive import HistoryArchive,paced_download,utc
from ex_daily_official import league_reviews
o=Path(sys.argv[1])
old=o/'prior/daily-operations/de2/20261210T203000/weekly-input'
pack=next(old.glob('*/receipt.json'))
read_forecast_pack(pack)
rows=json.loads((pack.parent/'forecasts/daily-analysis.json').read_bytes())
receipt=json.loads(pack.read_bytes())
tracked=[]
for r in rows:
 f=r['fixture']
 if not utc(receipt['created_at']) < utc(f['kickoff_at']): continue
 tracked.append(dict(event_id=f['event_id'],kind='PREMATCH_TRACKED_FIXTURE',league='de.2',season=2026,teams=f['team_ids'],kickoff=f['kickoff_at'],names={s:f[s] for s in ('home','away')},forecast_at=r['as_of'],sealed_at=receipt['created_at']))
packs=o/'new-results'; result=packs/'round15'
cache=result/'settlement-cache'
fetch=paced_download(.35)
reviews,errors=league_reviews(tracked,HistoryArchive(cache,12,fetch=fetch))
ok,prov,pending=settle(tracked,HistoryArchive(cache,len(tracked),fetch=fetch),None,reviews,expected_kind='PREMATCH_TRACKED_FIXTURE')
if ok:
 (result/'settlement').mkdir(parents=True,exist_ok=True)
 (result/'settlement/tracked-verified-outcomes.jsonl').write_bytes(jsonl(ok))
 (result/'receipt.json').write_text(json.dumps(dict(created_at=datetime.now(UTC).isoformat(),kind='LOCAL_VERIFIED_RESEARCH_SETTLEMENT'))+'\n')
verified={}
archive_history(packs,[],datetime.now(UTC),verified_outcomes=verified)
now=datetime.now(UTC)
outcomes=[v[1] for v in verified.values()]
a=settled_production_samples(old,outcomes,now); b=settled_production_samples(old,outcomes,now)
assert a==b
report=dict(archived_live=len(rows),tracked=len(tracked),official=len(verified),first_samples=len(a),second_samples=len(b),pending=pending,provisional=prov,source_errors=errors)
(o/'weekly-round15.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if not isinstance(v,list)})
