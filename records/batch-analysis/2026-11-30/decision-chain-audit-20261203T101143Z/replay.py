import csv,json,sys,hashlib
from pathlib import Path
from datetime import timedelta
from collections import Counter
from ex_history_archive import HistoryArchive,utc
from ex_auto_control import auto_control
from ex_fixture_odds import check_fixture
from ex_daily_research import corroborated_fixture,reviewed_fixture_calendars,MARKET_KEYS
from ex_decision import MARKETS, execute_pup
from ex_research_scorelines import reconcile, research_pup
from ex_model_optimization import score
from run_ucl_matchday_inputs import market_quotes,fractional_research_quotes
p,w,work=map(Path,sys.argv[1:])
base=w/'records/batch-analysis'
orig=base/'2026-11-30/daily-research-20261130T071118Z'
load=lambda path:json.loads(path.read_bytes())
seal=load(orig/'seal.json')
for k,h in seal['file_sha256'].items():assert hashlib.sha256((orig/k).read_bytes()).hexdigest()==h
modelsdir=base/'2026-11-27/daily-close-1501-trt'
mp=modelsdir/'model-parameters.json'
assert hashlib.sha256(mp.read_bytes()).hexdigest()==load(modelsdir/'seal.json')['file_sha256'][mp.name]
models=load(mp)
source=load(orig/'decision.json'); original={f['fixture']['event_id']:f for f in source['fixtures']}
archive=HistoryArchive(work/'cache',0)
rows=[]
for d in load(orig/'daily-analysis.json'):
 f=d['fixture']; e=f['event_id']; r=original[e]
 time=d['as_of']; at=utc(time); kickoff=utc(f['kickoff_at']); board=source['states'][e]['source']
 baseline=(d['domestic_research'] or {}).get('baseline')
 pup=execute_pup(d['markets']['markets'], MARKETS, d['market_values'],
                 d['domestic_research'].get('baseline') if d['domestic_research'] else None, requested=True)
 assert pup==r['production_pup']
 chosen=r['probabilities'][r['validation_choice']]
 distribution=reconcile(chosen)
 assert distribution==r['scoreline_checks'][r['validation_choice']]
 assert research_pup(chosen,distribution,pup['market_reasons'])==r['research_pup']
 percent={k:100*baseline[v] for k,v in MARKET_KEYS.items()} if baseline else {k:100*v for k,v in d['venue5_research'].items()}
 if not baseline:percent['MSX']=max(0.,100-percent['MS1']-percent['MS2'])
 old_fixture=corroborated_fixture(f,board,at)
 assert old_fixture==d['fixture_evidence']
 reviewed=utc(reviewed_fixture_calendars()[f['date']][f['league']]['reviewed_at'])
 fixture=corroborated_fixture(f,board,reviewed+timedelta(microseconds=1))
 assert fixture['status']=='FIXTURE_CROSS_VERIFIED'
 for m in MARKETS:
  mv=d['market_values'][m]; quotes=mv['observed_quotes']; price=None
  for q in quotes:
   raw,stamp=archive._load({'url':q['source'],'retrieved_at':q['observed_at'],'sha256':q['sha256'],'size':(work/'cache'/'raw'/q['sha256']).stat().st_size},q['source'])
   assert stamp<at<kickoff
   data=json.loads(raw)
   if 'events' in data:
    event,=[x for x in data['events'] if x['id']==e]
    match,=event['competitions']
    assert utc(match['date'])==kickoff
    assert {x['homeAway']:str(x['team']['id']) for x in match['competitors']}==f['team_ids']
    assert q in market_quotes(match['odds'],{'url':q['source'],'retrieved_at':q['observed_at'],'sha256':q['sha256']},time)
   else:
    header=data['header']; match,=header['competitions']
    assert header['id']==e and utc(match['date'])==kickoff
    assert {x['homeAway']:str(x['team']['id']) for x in match['competitors']}==f['team_ids']
    options=[opt for k in ('odds','pickcenter') for opt in market_quotes(data.get(k),{'url':q['source'],'retrieved_at':q['observed_at'],'sha256':q['sha256']},time)]
    assert q in options
  if quotes and mv['odds_lock']['status']=='VERIFIED_INPUT':
   assert len({(q['bookmaker'],q['decimal_odds']) for q in quotes})==1
   price=quotes[0]['decimal_odds']
  gate={'status':'BASELINE_ONLY','fixture_lock':check_fixture(f,time),'market_baselines_pct':percent,'recompute_consistent':d['tur2'],
        'league':f['league'],'as_of':time,'full_historical_windows':bool(baseline),'live_evidence_window':d['live_evidence_window'],
        'live_evidence_starts_at':d['live_evidence_starts_at'],'market':m,'odds_lock':mv['odds_lock']}
  x=auto_control(gate,fixture_evidence=old_fixture,context_evidence=d['context_acceptance'],pup_requested=False)
  assert x==r['archived_auto_control'][m],(e,m,x,r['archived_auto_control'][m])
  after=auto_control(gate,fixture_evidence=fixture,context_evidence=d['context_acceptance'],pup_requested=False)
  assert after['issues']==[i for i in x['issues'] if i!='fixture_sources:unverified']
  model=r['validation_choice']; v=score(models[model],r['inputs'],m)
  assert abs(v-r['probabilities'][model][m])<1e-14
  rows.append({'event':e,'match':f['home']+' – '+f['away'],'market':m,'model':model,'p':v,
    'old_fixture':old_fixture,'after_fixture_only_simulation':fixture,'history_windows':d['domestic_diagnostics'],
    'workload':r['workload_evidence'],'research_components':d['component_research'][m],
    'context':d['context_acceptance'],'tur2':d['tur2'],'pup':r['research_pup'],'production_pup':r['production_pup'],
    'quotes':quotes,'price':price,'breakeven':1/price if price else None,'research_gap':v-1/price if price else None,
    'ev':None,'first_issue':next(iter(x['issues']),None),'prior':x,'after':after})
assert len(rows)==32 and sum(x['price'] is not None for x in rows)==18
(p/'replay.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print('prior',Counter(x['prior']['status'] for x in rows),'after',Counter(x['after']['status'] for x in rows),'first',Counter(x['first_issue'] for x in rows))
print('issues',Counter(i for x in rows for i in x['after']['issues']))
