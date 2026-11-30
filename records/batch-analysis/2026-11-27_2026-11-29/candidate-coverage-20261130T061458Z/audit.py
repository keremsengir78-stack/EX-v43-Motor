import ast,csv,hashlib,json,sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import mean
root,out=map(Path,sys.argv[1:])
base=root/'records/batch-analysis'
quality=base/'2026-11-27_2026-11-29/quality-audit-20261130T053859Z'
def read(p,name):
 seal=json.loads((p/'seal.json').read_bytes())
 raw=(p/name).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==seal['file_sha256'][name]
 return raw
q=json.loads(read(quality,'report.json'))
verified={r['event_id']:r for r in q['verified']}
rows=[]; selections=[]
for day,tag,commit in [('27','2039','a4f14f67'),('28','1629','8acadc45'),('29','1831','c55d6d5d')]:
 p=base/f'2026-11-{day}'/f'daily-refresh-{tag}-trt'
 seal=json.loads((p/'seal.json').read_bytes())
 states={r['fixture']['event_id']:r for r in json.loads(read(p,'decision-refresh.json'))['fixtures']}
 rankings=json.loads(read(p,'rankings.json'))[f'2026-11-{day}']['at_least_70']
 selections.extend((r['id'],r['market']) for r in rankings)
 for r in csv.DictReader(read(p,'all-markets.csv').decode('utf-8-sig').splitlines()):
  x=states.get(r['id'])
  if not r['new'] or not x or r['id'] not in verified:continue
  assert datetime.fromisoformat(seal['sealed_at'])<datetime.fromisoformat(x['fixture']['kickoff_at'])
  m=r['market']; prob=float(r['new']); y=verified[r['id']]
  assert prob==x['probabilities'][r['model']][m]
  assert x['fixture']['team_ids']==y['teams']
  odds=(x['market_values'].get(m) or {}).get('odds_lock') or {}
  ctl=(x.get('archived_auto_control') or {}).get(m,{})
  diag=q['fixture_diagnostics'][r['id']]
  rows.append(dict(date=r['date'],trt=r['TRT'],event_id=r['id'],match=r['match'],league=x['fixture']['league'],
       market=m,model=r['model'],probability=prob,at_least_70=prob>=.70,
       actual=y['labels'][m],score='-'.join(map(str,y['score'])),decimal_odds=float(r['odds']) if r['odds'] else None,
       odds_lock=odds.get('status'),odds_issues=odds.get('issues'),decision=r['control'],issues=ast.literal_eval(r['issues']),
       ex_g_status=(ctl.get('ex_g') or {}).get('status'),ex_g_probability=(ctl.get('ex_g') or {}).get('probability'),
       ex_final_allowed=ctl.get('ex_final_allowed'), source_commit=commit,
       missing_form_windows={side:v.get('missing') for side,v in diag['baseline_form_windows_by_side'].items()},
       model_eligibility=x.get('model_eligibility'), alternatives={k:v[m] for k,v in x['probabilities'].items() if k!=r['model'] and m in v},
       workload_available=diag['kickoff_workload_available']))
assert len(rows)==len({(r['event_id'],r['market']) for r in rows})==352
assert len({r['event_id'] for r in rows})==88
assert set(selections)=={(r['event_id'],r['market']) for r in rows if r['at_least_70'] and r['decision']!='PASS'}
def summarize(v):
 probs=[r['probability'] for r in v]
 return {'n':len(v),'distinct_probabilities_12dp':len({round(p,12) for p in probs}),'mean':mean(probs),'max':max(probs),
       'ranges':{'<60':sum(p<.6 for p in probs),'60–<65':sum(.6<=p<.65 for p in probs),'65–<70':sum(.65<=p<.7 for p in probs),'≥70':sum(p>=.7 for p in probs)},
       'verified_prices':sum(r['odds_lock']=='VERIFIED_INPUT' and r['decimal_odds'] is not None for r in v),
       'pass':sum(r['decision']=='PASS' for r in v),'decisions':dict(Counter(r['decision'] for r in v)),
       'ex_g':sum(r['ex_g_probability'] is not None for r in v),'final':sum(r['ex_final_allowed'] is True for r in v),
       'actual_ge70':sum(r['actual'] for r in v if r['at_least_70']),
       'other_model_ge70_among_selected_below':sum(not r['at_least_70'] and any(p>=.7 for p in r['alternatives'].values()) for r in v)}
summary={'market':{},'model':{},'date':{},'league':{},'candidates':[r for r in rows if r['at_least_70']],
         'all':summarize(rows),'blockers':dict(Counter(i for r in rows for i in r['issues']))}
for k in ('market','model','date','league'):
 summary[k]={v:summarize([r for r in rows if r[k]==v]) for v in sorted({r[k] for r in rows})}
summary['venue5_missing_sample_teams']=dict(Counter(m for r in rows if r['market']=='KG_VAR' and r['model']=='STAT_VENUE5' for xs in r['missing_form_windows'].values() for m in (xs or [])))
summary['venue5_workload_missing_fixtures']=sum(not r['workload_available'] for r in rows if r['market']=='KG_VAR' and r['model']=='STAT_VENUE5')
(out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
with (out/'match-markets.csv').open('w',newline='',encoding='utf-8-sig') as f:
 writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows({k:(json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v) for k,v in r.items()} for r in rows)
