import math,json
from pathlib import Path
from collections import Counter
from datetime import timedelta
from statistics import mean
from ex_performance_v1 import replay,forecast,EUROPE
from run_ex_prospective_pipeline import portable_facts
from ex_model_challengers import date_partitions
p=Path('../ex-dec09-user-run/2026-12-09/v1-research-inputs.jsonl')
facts=[{**r,'finished':r['kickoff']+timedelta(days=7)} for r in portable_facts(p) if r['score'] is not None and r['finished']]
rows=sorted([(r['kickoff'].date(),r,x) for r,x in replay(facts,[r for r in facts if r['competition'] in EUROPE])],key=lambda x:x[0])
tr,va,ts=date_partitions(rows)
ts=[r for r in ts if r[1]['competition']=='uefa.champions']
out={}
for key in ['1.5 ÜST','1X','X2']:
 vals=[]
 for _,r,f in ts:
  v=forecast(f,(0,.5,0,1))[1]; l=v['lambda_home']+v['lambda_away']; h,a=r['score']
  opts={'1.5 ÜST':(1-math.exp(-l)*(1+l),h+a>1),'1X':(1-v['away_win'],h>=a),'X2':(1-v['home_win'],a>=h)}
  vals.append(opts[key])
 high=[y for prob,y in vals if prob>.70]
 out[key]={'pairs':len(vals),'high_n':len(high),'high_hits':sum(high),'brier':mean((p-y)**2 for p,y in vals)}
print(out)
