import csv,json,math
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timedelta
base=Path('..')
combined=[]; days={}
for day,run in [(8,'ex-dec08-09-refresh-user'),(9,'ex-dec08-09-refresh-user'),(10,'ex-dec10-user-run')]:
 p=base/run
 report=json.loads((p/'report.json').read_text())
 stamp=datetime.fromisoformat(report['sealed_at'])
 rows=[r for r in csv.DictReader((p/'live-markets.csv').open()) if r['kickoff_trt'].startswith(f'2026-12-{day:02}')]
 for r in rows:
  r['prob']=float(r['research_probability']) if r['research_probability'] else None
  r['quote']=json.loads(r['verified_quotes'])
  kickoff=datetime.fromisoformat(r['kickoff_trt'])
  r['valid_quote']=[q for q in r['quote'] if kickoff-timedelta(hours=48)<=datetime.fromisoformat(q['observed_at'])<min(kickoff,stamp) and q['decimal_odds']>1.19]
  r['live']=kickoff-timedelta(hours=48)<=stamp<kickoff
  r['issues_set']=set(r['issues'].split(';'))
 combined+=rows
 ok=[x for x in rows if x['prob'] is not None]
 hi=[x for x in ok if x['prob']>.70]
 days[day]=dict(n=len(rows)//4,calculated=len(ok)//4,markets=len(rows),high_p=len(hi),high_games=len({x['event'] for x in hi}),price=sum(bool(r['quote']) for r in rows),price_live=sum(bool(r['valid_quote']) for r in rows),high_price=sum(bool(x['valid_quote']) for x in hi),live=sum(r['live'] for r in rows)//4,issues=dict(Counter(k for r in rows for k in r['issues_set'])),decisions=dict(Counter(x['production_decision'] for x in rows)),high=[(x['home'],x['away'],x['market'],round(x['prob'],4),x['live'],len(x['valid_quote'])) for x in hi])
def derived(x):
 p=x['2.5_UST']['prob']
 lo,hi=0.,15.
 for _ in range(60):
  mean=(lo+hi)/2
  tail=1-math.exp(-mean)*(1+mean+mean*mean/2)
  if tail<p:lo=mean
  else:hi=mean
 m=(lo+hi)/2
 return {'1.5_UST':1-math.exp(-m)*(1+m),'1X':1-x['MS2']['prob'],'X2':1-x['MS1']['prob']}
by=defaultdict(dict)
for r in combined:
 if r['model']=='PERFORMANCE-V1' and r['prob'] is not None: by[r['event']][r['market']]=r
alt={e:derived(x) for e,x in by.items() if len(x)==4}
for m in ('1.5_UST','1X','X2'):
 print(m,sum(d[m]>.70 for d in alt.values()),'/',len(alt))
print('alt any',sum(max(x.values())>.7 for x in alt.values()))
print('thresholds',[(t,len({x['event'] for x in combined if x['prob'] is not None and x['prob']>t}),sum(x['prob'] is not None and x['prob']>t and bool(x['valid_quote']) for x in combined)) for t in (.7,.68,.65,.60)])
print(json.dumps(days,ensure_ascii=False,indent=2))
out=dict(days=days,alternative_research_only=dict(v1_matches=len(alt),over70={m:sum(x[m]>.70 for x in alt.values()) for m in ('1.5_UST','1X','X2')},unique_any=sum(max(x.values())>.7 for x in alt.values())))
(Path(__file__).parent/'report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
