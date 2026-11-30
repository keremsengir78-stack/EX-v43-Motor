import csv,hashlib,json,sys
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from ex_history_archive import utc,HistoryArchive,paced_download
from ex_component_workload_recovery import completion_tasks,collect_completions
from run_ucl_matchday_inputs import observed_load
from run_ex_model_optimization import replay
from run_ex_research_scorelines import audit
from ex_decision import MARKETS
p,root=map(Path,sys.argv[1:]);out=p/'out';base=root/'records/batch-analysis'
load=lambda path:json.loads(path.read_bytes())
dump=lambda path,x:path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sealed(directory,name):
 data=(directory/name).read_bytes()
 assert hashlib.sha256(data).hexdigest()==load(directory/'seal.json')['file_sha256'][name]
 return data
daily=load(out/'daily-analysis.json'); manifest=load(out/'capture.json')
tz=ZoneInfo('Europe/Istanbul'); run_day='2026-11-30'
archive=HistoryArchive(p/'cache',0)
states={}
for league,r in manifest['reports'].items():
 blob,stamp=archive._load(r['board'],r['board']['url'])
 for e in json.loads(blob)['events']:
  kick=utc(e['date'])
  if kick.astimezone(tz).date().isoformat()!=run_day:continue
  c,=e['competitions']; status=e['status']['type']
  teams={v['homeAway']:str(v['team']['id']) for v in c['competitors']}
  states[str(e['id'])]={'status':status['name'],'state':status['state'],'kickoff':kick.isoformat(),'teams':teams,'names':e['name'],'league':league,'source':r['board']}
obs=load(Path('/tmp/ex1127-components/workload-recovery.json'))['events']
for row in daily:
 f=row['fixture']; src=row['observed_inputs']['summary_source']
 blob,at=archive._load(src,src['url'])
 payload=json.loads(blob)
 recent=observed_load({'lastFiveGames':payload.get('lastFiveGames') or []},f['team_ids'].values(),at,utc(f['kickoff_at']))
 for side,team in f['team_ids'].items():
  if team in recent:
   row['observed_inputs']['workload'].setdefault(side,{})['source_recent_schedule']=recent[team]
tasks=completion_tasks(daily,obs,datetime.now(timezone.utc))
completion=HistoryArchive(p/'completion-cache',len(tasks),fetch=paced_download(.4))
completed,issues=collect_completions(tasks,completion);obs.update(completed)
now=datetime.now(timezone.utc)
official=load(p/'official.json')
for row in daily:
 f=row['fixture']; event=f['event_id']; state=states[event]
 assert state['teams']==f['team_ids'] and utc(state['kickoff'])==utc(f['kickoff_at'])
 state['official_review']=official.get(event)
 if state['official_review']:
  assert state['official_review']['kickoff']==state['kickoff']
  assert state['official_review']['teams']==f['team_ids']
valid=[r for r in daily if states[r['fixture']['event_id']]['state']=='pre' and 'POSTPON' not in states[r['fixture']['event_id']]['status']
 if now<utc(r['fixture']['kickoff_at']) and states[r['fixture']['event_id']]['official_review']]
models=json.loads(sealed(base/'2026-11-27/daily-close-1501-trt','model-parameters.json'))
optimization=load(base/'2026-11-27_2026-11-29/model-optimization-0c50aee/sonuclar.json')
recomputed=replay([(r,now) for r in valid],{},obs,models,now)
report=audit({**optimization,'daily':recomputed},{r['fixture']['event_id']:r['domestic_diagnostics'] for r in valid})
rows=[]
for d,r,s in zip(valid,recomputed,report['fixtures'],strict=True):
 f=s['fixture']; e=f['event_id']; model=s['validation_choice']
 s.update(inputs=r['inputs'],model_eligibility=r['missing_by_model'],workload_evidence=r['kickoff_workload_evidence'],
  market_values=d['market_values'],official_fixture_review=official[e],engine_fixture_evidence=d['fixture_evidence'],
  context_acceptance=d['context_acceptance'],domestic_diagnostics=d['domestic_diagnostics'],production_pup=r['pup'],observed_inputs=d['observed_inputs'])
 for m in MARKETS:
  g=s['archived_auto_control'][m]; mv=d['market_values'][m]; quotes=mv['observed_quotes']
  odds=quotes[0]['decimal_odds'] if quotes and mv['odds_lock']['status']=='VERIFIED_INPUT' else None
  raw=(g.get('ex_g') or {}).get('probability')
  rows.append({'id':e,'TRT':utc(f['kickoff_at']).astimezone(tz).strftime('%H:%M'),'match':f['home']+' – '+f['away'],'market':m,
   'model':model,'research':s['probabilities'].get(model,{}).get(m),'old_research':None,'change':None,
   'odds':odds,'breakeven':1/odds if odds else None,'ex_g':raw,'ev':raw*odds-1 if raw is not None and odds else None,
   'control':g['status'],'final':g['ex_final_allowed'],'issues':g['issues']})
rank=sorted((r for r in rows if r['research'] is not None and r['control']!='PASS'),key=lambda r:(-r['research'],r['TRT'],r['id'],r['market']))
top=[];seen=set()
for row in rank:
 if row['id'] not in seen:top.append(row);seen.add(row['id'])
report.update(states=states,completion_sources=completed,completion_issues=issues,cutoff=now.isoformat(),
 eligible=len(valid),counts=dict(Counter(r['control'] for r in rows)),skipped=[v for k,v in states.items() if k not in {r['id'] for r in rows}])
dump(p/'decision.json',report)
dump(p/'rankings.json',{'top7':top[:7],'at_least_70':[r for r in rank if r['research']>=.70]})
assert len({(r['id'],r['market']) for r in rows})==len(rows)==len(valid)*4
with (p/'all-markets.csv').open('w',newline='',encoding='utf-8-sig') as f:
 if rows:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
