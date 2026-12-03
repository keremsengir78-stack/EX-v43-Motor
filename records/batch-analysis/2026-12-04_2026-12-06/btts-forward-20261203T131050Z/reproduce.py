import json, hashlib, sys
from pathlib import Path
from datetime import datetime, timezone,timedelta
from statistics import mean
from research.btts_independent import CUTOFF,FIRST_FORWARD_DAY,TRT,model_rows,candidate,compare
from ex_history_archive import utc
from ex_history_sources import teams
from run_ex_historical_evidence import replay_archived_facts
from run_ex_prospective_pipeline import portable_facts,archive_history
from ex_leagues import APPROVED_LEAGUES
a,base,cache,facts_path=map(Path,sys.argv[1:])
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n')
b=a/'records/batch-analysis/2026-11-30'
old={}
for pattern,file in [('btts-independent-*','forward-predictions.json'),('btts-followup-*','new-predictions.json')]:
 for d in sorted(b.glob(pattern)):
  s=load(d/'seal.json')
  for n in (file,):
   assert sha(d/n)==s['file_sha256'][n]
  for r in load(d/file):
   assert utc(r['as_of'])<=utc(s['sealed_at'])<utc(str(r['kickoff']))
   old.setdefault(r['event_id'],r)
frozen=next(b.glob('btts-independent-*'))
dev=frozen/'development.json'
assert sha(dev)==load(frozen/'seal.json')['file_sha256'][dev.name]
cfg=load(dev)
assert cfg['selected']=='side_calibration'
src=next(base.glob('favorite-forward-*')); s=load(src/'seal.json')
for n in ('favorite-predictions.json','excluded.json','raw-boards.tar.gz'):
 assert sha(src/n)==s['file_sha256'][n]
targets=[]; source_files={}
for p in (cache/'captures').rglob('*.json'):
 m=load(p)
 if 'url' in m:source_files[m['url']]=m
sources={}
def add(e,ko,teams_expected,league,url):
 if e in old:return
 meta=source_files.get(url)
 if not meta:return
 if url not in sources:
  p=cache/'raw'/meta['sha256']
  assert sha(p)==meta['sha256']
  sources[url]={r['id']:r for r in load(p)['events']}
 r=sources[url].get(e)
 if not r:return
 m,=r['competitions']; state=r['status']['type']
 if (state['state']!='pre' or state.get('completed') or 'POSTPON' in state.get('name','').upper()
     or utc(r['date'])!=utc(ko) or utc(m['date'])!=utc(ko) or m['id']!=e or teams(m)!=teams_expected):return
 targets.append(dict(event_id=e,kickoff=utc(ko),competition=APPROVED_LEAGUES[league][1],
                     teams=teams_expected,as_of=utc(meta['retrieved_at']),fixture_source=meta))
for r in load(src/'favorite-predictions.json'):
 add(r['event_id'],r['kickoff'],r['team_ids'],r['league'],r['fixture_source']['url'])
for r in load(src/'excluded.json'):
 f=r['fixture'];add(r['event_id'],f['kickoff_at'],f['team_ids'],f['league'],f['fixture_source'])
cut=min(t['as_of'] for t in targets)
root=Path('/tmp/ex-history-proof-input')
facts=[r for r in replay_archived_facts(root,portable_facts(facts_path),cut)
       if (r['kickoff']<CUTOFF or r['kickoff']>=FIRST_FORWARD_DAY) and r['captured_at'] and r['captured_at']<cut]
calculated={r['event_id']:r for r in model_rows(facts,targets)}
now=datetime.now(timezone.utc)
rows=[{**r,'candidate':candidate(r,cfg['coefficients']),'forecast_at':now}
      for r in calculated.values() if r['league'] is not None and r['as_of']<=now<r['kickoff']]
assert all('score' not in r for r in rows)
all_rows={**old,**{r['event_id']:r for r in rows}}
verified={}; conflicts=set()
archive_history(root/'settlement-and-performance',[],now,verified_outcomes=verified,conflicts=conflicts)
settled=[];pending=[]
for e,r in all_rows.items():
 v=verified.get(e,(None,None))[1]
 if e not in conflicts and v and APPROVED_LEAGUES[v['league']][1]==r['competition'] and v['teams']==r['teams'] and utc(v['kickoff'])==utc(str(r['kickoff'])):
  settled.append({**r,'kickoff':utc(str(r['kickoff'])),'score':v['score']})
 else:pending.append({'event_id':e,'reason':'CONFLICT' if e in conflicts else 'UPCOMING' if utc(str(r['kickoff']))>now else 'NO_ACCEPTED_SCORE'})
out=base/now.strftime('btts-forward-%Y%m%dT%H%M%SZ');out.mkdir()
write(out/'new-predictions.json',rows)
write(out/'report.json',{'state':'INTERIM','previous':len(old),'new':len(rows),'total':len(all_rows),
 'fixture_candidates':len(targets),'missing_full_form':len(targets)-len(calculated),
 'missing_league_reference':sum(r['league'] is None for r in calculated.values()),
 'metrics':compare(settled,('ex','league','candidate')),'pending':pending,
 'sealed_high_counts':{k:sum(r[k]>=.7 for r in all_rows.values()) for k in ('ex','league','candidate')},
 'frozen_development_sha256':sha(dev),'fixture_pack_sha256':sha(src/'raw-boards.tar.gz'),
 'history_sha256':sha(facts_path),'catalog_checked_this_run':False})
write(out/'verified.json',settled)
(out/'reproduce.py').write_bytes(Path(__file__).read_bytes())
write(out/'seal.json',{'sealed_at':now.isoformat(),'sealed_at_trt':now.astimezone(TRT).isoformat(),'file_sha256':{p.name:sha(p) for p in out.iterdir()}})
print(out)
