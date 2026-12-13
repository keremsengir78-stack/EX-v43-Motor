from pathlib import Path
from datetime import datetime, UTC
import gzip,json,re
from html import unescape
from ex_history_archive import HistoryArchive, utc
from research.settle_v1_calibration_arms import read_arms
from run_ex_prospective_pipeline import settle, jsonl, archive_history
root=Path('/workspace/work/ex-v1-dec13-run')
base=Path('records/batch-analysis')
result=root/'arms/comparison-results'
cache=HistoryArchive(result/'settlement-cache',0)
audit=base/'uel-uecl-dec10-result-audit-20261211'
checked=json.loads((audit/'report.json').read_text())['outcomes']
arms=[*base.glob('v1-*-strategy-20261209'),*base.glob('ex-v1-automation-20261210/forward-*'),*base.glob('ex-v1-automation-20261211/addition/forward-*')]
now=datetime.now(UTC)
due,_=read_arms(arms,now)
provisional={r['event_id']:r for r in json.loads((root/'arms/report.json').read_text())['collection']['provisional']}
forecasts=[]; reviews=[]
for event,row in provisional.items():
    evidence=checked.get(event)
    if not evidence or evidence['status']!='VERIFIED_FOR_RESEARCH_RESULT_AUDIT': continue
    league=row['league']
    source=evidence['official_score_source']
    raw=gzip.decompress((audit/f'uefa-{league}.html.gz').read_bytes())
    published=utc(source['observation'])
    meta=cache.import_capture(source['url'],raw,published,source['sha256'])
    kickoff=utc(row['kickoff'])
    teams=evidence['names']
    if (utc(evidence['kickoff_utc'])!=kickoff or evidence['provider_team_ids']!=[row['teams'][s] for s in ('home','away')] or evidence['official_score']!=row['score']): continue
    block=re.split(r"<h2\b",raw.decode().split("Thursday 10 December 2026</b>",1)[1],maxsplit=1)[0]
    match_id=evidence["official_event"]
    scores=set()
    for label in re.findall(r'/match/'+re.escape(match_id)+r'--[^"]+"[^>]*>([^<]+)</a>',block):
        match=re.fullmatch(r".+? (\d{1,2})-(\d{1,2}) .+",unescape(label).strip())
        if match:
            scores.add(tuple(map(int,match.groups())))
    if scores!={tuple(row["score"])}: continue
    forecast=due[event][0]
    seal=forecast['sealed_at']
    forecasts.append(dict(row,kind='PREMATCH_TRACKED_FIXTURE',names=forecast['names'],forecast_at=seal,sealed_at=seal))
    reviews.append(dict(date=kickoff.date().isoformat(),source=source['url'],source_match_id=match_id,league=league,home=forecast['names']['home'],away=forecast['names']['away'],score=row['score'],scope='REVIEWED_OFFICIAL_RESULT',verified_at=published.isoformat(),evidence=[meta]))
accepted,unverified,pending=settle(forecasts,cache,None,reviews,expected_kind='PREMATCH_TRACKED_FIXTURE')
print(len(forecasts),len(accepted),len(unverified),len(pending))
if accepted:
    dest=result/'settlement/tracked-verified-outcomes.jsonl'
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(jsonl(accepted))
    (result/'receipt.json').write_text(json.dumps({'kind':'LOCAL_VERIFIED_RESEARCH_SETTLEMENT','created_at':datetime.now(UTC).isoformat()})+'\n')
    verified={}
    archive_history(root/'arms',[],datetime.now(UTC),verified_outcomes=verified)
    assert set(verified)=={r['event_id'] for r in accepted}
