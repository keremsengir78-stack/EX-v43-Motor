from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,UTC
import json,math
from research.performance_v1_approval import run
p=Path('records/batch-analysis')
o=Path('/workspace/work/ex-v1-dec31-run')
d=p/'ex-v1-automation-20261230-morning'
def read(f):return json.loads(f.read_text())
def write(name,value): (d/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
funnel=defaultdict(dict)
for f in [*o.glob('addition/*/forward.json'),*o.glob('fresh-addition/*/forward.json')]:
 for row in read(f):
  for method,scores in row['scores'].items():
   if 'market' in row: scores={row['market']:scores}
   else: assert math.isclose(sum(v['probability'] for v in scores.values()),1,abs_tol=1e-12)
   for m,v in scores.items():
    q=row.get('quote') if 'market' in row else row['quotes'].get(m)
    c=funnel[m].setdefault(method,Counter())
    c.update(rows=1,high=int(v['at_least_70']),priced=int(q is not None),ex_d=int(v['ex_d'] is not None),high_positive=int(v['at_least_70'] and q is not None and q['decimal_odds']>1.19 and v['ex_d']>0))
write('forward-funnel.json',funnel)
a=[p/'ex-v1-automation-20261211/daily',p/'ex-weekend-20261211-13-live-20261211/engine',p/'ex-v1-automation-20261217/daily',p/'ex-weekend-20261218-20-20261217/engine',p/'ex-v1-automation-20261220/next',p/'ex-v1-automation-20261221/daily',p/'ex-v1-automation-20261225/daily',p/'ex-v1-automation-20261226/daily',p/'ex-v1-automation-20261227/daily',p/'ex-v1-automation-20261228/daily',p/'ex-v1-automation-20261229/daily',o/'daily']
v=run(Path('/workspace/work/ex-packs/records/batch-analysis/performance-v1-forward-20261204T134810Z'),a,o/'packs',{},datetime.now(UTC))
write('v1-progress.json',v)
print({k:(x['independent_examples'],x['completed_test_weeks'],x['status']) for k,x in v['markets'].items()})
print({m:dict(ms.get('raw_v1',{})) for m,ms in funnel.items()})
