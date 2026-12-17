from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,UTC
from hashlib import sha256
import csv,json,math
from research.performance_v1_approval import run
p=Path('records/batch-analysis')
d=p/'ex-v1-automation-20261217'
o=Path('/workspace/work/ex-v1-dec17-run')
def write(name,obj):
    (d/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def read(path): return json.loads(path.read_text())
daily=o/'daily'
full=read(daily/'report.json')
short={r['event_id']:r for r in read(daily/'short-form-challenger.json')['fixtures']}
index=list(csv.DictReader((p/'uel-uecl-dec10-completion-20261210/open-form-windows.csv').open()))
clubs=defaultdict(list)
for row in index: clubs[row['club_id']].append(row)
matches=[]
for r in short.values():
    if r['league'] not in ('UEL','UECL'): continue
    sides={side:clubs[t] for side,t in r['teams'].items() if t in clubs}
    if sides:
        matches.append(dict(event=r['event_id'],names=r['names'],clubs=r['teams'],matched_open_windows=sides,full_v1=r['current_model_name']=='PERFORMANCE-V1',short_markets=r.get('markets'),sample_counts=r.get('sample_counts'),sample_ids=r.get('sample_ids'),scope=r.get('scope'),reason=r.get('reason')))
w=dict(cutoff=full['cutoff'],old_open_matches=len({r['event'] for r in index}),old_open_sides=len(index),matching_new_matches=len(matches),full_v1=sum(r['full_v1'] for r in matches),short_4=sum(len(r['short_markets'] or {})==4 for r in matches),matches=matches)
write('criterion-06.json',w)
markets=defaultdict(dict)
for path in (o/'addition').glob('*/forward.json'):
    for row in read(path):
        for method,scores in row['scores'].items():
            if 'market' in row: scores={row['market']:scores}
            else: assert math.isclose(sum(v['probability'] for v in scores.values()),1,abs_tol=1e-12)
            for market,v in scores.items():
                q=row.get('quote') if 'market' in row else row['quotes'].get(market)
                c=markets[market].setdefault(method,Counter())
                c.update(rows=1,high=int(v['at_least_70']),price=int(q is not None),ex_d=int(v['ex_d'] is not None),high_positive=int(v['at_least_70'] and q is not None and q['decimal_odds']>1.19 and v['ex_d']>0))
write('forward-funnel.json',markets)
a=[p/'ex-v1-automation-20261211/daily',p/'ex-weekend-20261211-13-live-20261211/engine',daily]
progress=run(Path('/workspace/work/ex-packs/records/batch-analysis/performance-v1-forward-20261204T134810Z'),a,o/'packs',{},datetime.now(UTC))
write('v1-progress.json',progress)
write('seal.json',{'sha256':{'criterion-06.json':sha256((d/'criterion-06.json').read_bytes()).hexdigest()}})
if matches:
    write('queue-delta.json',[dict(id='criterion-06',file='criterion-06.json',observed_at=full['sealed_at'],source=str(d/'criterion-06.json'),status='WAITING_INPUT',next_trigger='Kalan takım/saha pencereleri için yeni tamamlanmış olay veya ikinci kaynak kanıtı')])
print({k:v for k,v in w.items() if k!='matches'})
print({k:(v['independent_examples'],v['completed_test_weeks']) for k,v in progress['markets'].items()})
print({k:{m:dict(v) for m,v in ms.items()} for k,ms in markets.items()})
