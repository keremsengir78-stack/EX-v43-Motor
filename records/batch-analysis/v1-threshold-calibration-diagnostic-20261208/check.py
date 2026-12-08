from pathlib import Path
import json, math
from collections import Counter
from datetime import timedelta,datetime,timezone
from statistics import mean
from ex_performance_v1 import KEYS,EUROPE,forecast,replay
from ex_historical_features import market_labels
from ex_model_challengers import date_partitions,fit_offset,sigmoid
from run_ex_prospective_pipeline import portable_facts
from research.performance_v1_approval import SETTINGS

p=Path('../ex-dec08-09-refresh-user/2026-12-09/v1-research-inputs.jsonl')
facts=[f for f in portable_facts(p) if f['score'] is not None and f['finished']]
def availability(f,mode):
 return max(f['finished'],f['captured_at']) if mode=='observed' else f['kickoff']+timedelta(days=7)
def logit(p):
 p=max(1e-6,min(1-1e-6,p))
 return math.log(p/(1-p))
def measure(ps,ys):
 picked=[y for p,y in zip(ps,ys) if p>.70]
 return dict(n=len(ps),above70=len(picked),hits=sum(picked),brier=mean((p-y)**2 for p,y in zip(ps,ys)),
             logloss=-mean(math.log(max(1e-12,p if y else 1-p)) for p,y in zip(ps,ys)))
out={}
for mode in ('observed','kickoff_plus_7d_proxy'):
 timed=[{**f,'finished':availability(f,mode)} for f in facts]
 paired=[(r['kickoff'].date(),r,forecast(x,SETTINGS)[1]) for r,x in replay(timed,facts)]
 for scope in ('UCL','DOMESTIC'):
  cohort=[x for x in paired if (x[1]['competition']=='uefa.champions' if scope=='UCL' else x[1]['competition'] not in EUROPE)]
  split=date_partitions(cohort)
  if split is None:
   out[mode+'/'+scope]={'coverage':len(cohort),'status':'NO_CHRONOLOGICAL_SPLIT'}
   continue
  train,valid,test=split
  train=[x for x in train if availability(x[1],mode)<valid[0][1]['kickoff']]
  valid=[x for x in valid if availability(x[1],mode)<test[0][1]['kickoff']]
  result={'coverage':len(cohort),'split':[len(train),len(valid),len(test)],
          'test_dates':[str(test[0][0]),str(test[-1][0])]}
  out[mode+'/'+scope]=result
  if not train or not valid or not test:continue
  for market,k in KEYS.items():
   def data(chunk):
    return [(r[k],market_labels(*f['score'])[market]) for _,f,r in chunk]
   # Fit an intercept-only calibration using the early training sample.
   coefficient,=fit_offset([(logit(p),y,(1.,)) for p,y in data(train)],1)
   ps,ys=zip(*data(test))
   calibrated=[sigmoid(logit(p)+coefficient) for p in ps]
   result[market]={'raw':measure(ps,ys),'calibrated':measure(calibrated,ys),'intercept':coefficient}
q=Path('../ex-research-calibration-check/report.json')
q.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
