import csv,hashlib,json,sys
from collections import Counter
from pathlib import Path
from research.favorite_strength import evaluate
root,out=map(Path,sys.argv[1:])
base=root/'records/batch-analysis'
batch=base/'2026-11-27_2026-11-29'
def read(p,n):
 raw=(p/n).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==json.loads((p/'seal.json').read_bytes())['file_sha256'][n]
 return raw
market=json.loads(read(batch/'form-market-audit-20261130T062138Z','report.json'))
coverage=list(csv.DictReader(read(batch/'candidate-coverage-20261130T061458Z','match-markets.csv').decode('utf-8-sig').splitlines()))
data={}
for day,tag in [('27','2039'),('28','1629'),('29','1831')]:
 p=base/f'2026-11-{day}'/f'daily-refresh-{tag}-trt'
 data.update({f['fixture']['event_id']:f for f in json.loads(read(p,'decision-refresh.json'))['fixtures']})
picks={(r['event_id'],r['market']):r for r in coverage}
audit=[]
for k in ('MS1','MS2'):
 for r in market['market'][k]['market70_ex_below']:
  event=r['event_id']; x=data[event]; pick=picks[event,k]
  stats=x['probabilities']
  form=stats.get('STAT_FORM',{}).get(k); load=stats.get('STAT_WORKLOAD',{}).get(k)
  score=x.get('archived_reference_score_scenarios') or {}
  p=score.get('result_probabilities')
  reference_sides=(p.get('home_win'),p.get('away_win')) if p else None
  audit.append({**r,'market':k,'model':pick['model'],'inputs':x['new_inputs'],
                'strength_for_market':(x['new_inputs'].get('strength') or {}).get(k),
                'model_eligibility':x['model_eligibility'],'fallback_windows':json.loads(pick['missing_form_windows']),
                'stat_form':form,'stat_workload':load,'load_vs_form_delta':load-form if form is not None and load is not None else None,
                'archived_separate_poisson_home_away':reference_sides,
                'venue_advantage':'Home/away form enters inputs; no isolated match-specific coefficient in this seal',
                'separate_opponent_rating_applied_to_selected_probability':False,
                'standalone_opponent_rating_delta':None,'verified_price_expected_value':None,
                'market_minus_research':r['p_market']-r['ex']})
away={r['event_id']:r for r in market['market_matches']['MS2']}
rows=[]
for r in market['market_matches']['MS1']:
 e=r['event_id']; a=away[e]
 if not ('p_market' in r and 'p_market' in a):continue
 assert r['source']==a['source'] and r['raw_implied']==a['raw_implied']
 assert picks[e,'MS1']['model']==picks[e,'MS2']['model']
 ex1,ex2=r['ex'],a['ex']; market1,market2=r['p_market'],a['p_market']
 assert 0<=1-ex1-ex2<=1 and (r['actual']+a['actual'])<=1
 rows.append({'event_id':e,'match':r['match'],'score':r['score'],'label':0 if r['actual'] else 2 if a['actual'] else 1,
              'ex':[ex1,1-ex1-ex2,ex2],'market':[market1,1-market1-market2,market2],'source':r['source']})
assert len(rows)==87 and len(audit)==10
(out/'weekend-audit.json').write_text(json.dumps({'common':rows,'selected_disagreements':audit,'common_metrics':{k:evaluate(rows,k) for k in ('ex','market')}},ensure_ascii=False,indent=2)+'\n')
