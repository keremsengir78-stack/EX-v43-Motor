import csv
from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path

from ex_history_archive import utc
from research.performance_v1_approval import run
from research.prematch_evidence_review import TRT, sealed_file

root = Path(__file__).parent
daily = root/'daily'
old = Path('/tmp/ex-one-query')
sealed_file(old/'replay','report.json')
sealed_file(daily,'report.json')
prior = list(csv.DictReader((old/'replay'/'research-candidates.csv').open()))
live = list(csv.DictReader((daily/'live-markets.csv').open()))
assert len(live)==len({(r['event'],r['market']) for r in live})
index={(r['event'],r['market']):r for r in live}
meta={}
for path in daily.glob('*/daily-analysis.json'):
 for f in json.loads(path.read_bytes()):
    meta[f['fixture']['event_id']]=f
cut=datetime.now(timezone.utc)
updated=[]
for previous in prior:
 e,m=previous['event'],previous['market']
 row=index.get((e,m))
 f=meta.get(e)
 current=dict(previous,scope='BASELINE_CANDIDATE_RECHECK',
              new_probability=float(row['research_probability']) if row and row['research_probability'] else None,
              exact_seventy=float(previous['probability'])==.70,
              intended_direction='OVER' if m=='2.5_UST' else 'YES',
              intended_line=2.5 if m=='2.5_UST' else None,
              fixture_status='SCHEDULED_VERIFIED_ESPN' if f else 'MISSING',
              in_live_price_window=bool(f and f['live_evidence_window']),
              verified_odds=json.loads(row['verified_quotes']) if row else [],
              issues=row['issues'].split(';') if row else ['fixture:missing'])
 current['price_checks']=[dict(source=a['source'],observed_at=a['observed_at'],payload=a['payload'],
                              lines=a['observed_total_lines'],opening_lines=a['observed_opening_total_lines'],
                              status=a['unresolved'].get(m)) for a in
                              (f['observed_inputs'].get('odds_source_attempts',[]) if f else [])
                             if m in a['requested_markets']]
 current['first_open_condition']=(
      'verified_exact_price_missing' if not current['verified_odds'] else
      'live_48h_window_pending' if not current['in_live_price_window'] else
      next(iter(current['issues']),None))
 updated.append(current)
relevant=[r for r in updated if not r['exact_seventy'] and r['fixture_status']=='SCHEDULED_VERIFIED_ESPN']
report=dict(cutoff_trt=cut.astimezone(TRT).isoformat(),prior_candidates=len(prior),
            strict_over_70=len(relevant),exactly_70=sum(x['exact_seventy'] for x in updated),
            missing_price=sum(not x['verified_odds'] for x in relevant),
            missing_calibration=sum('exg:uncalibrated' in x['issues'] for x in relevant),
            other_open=sum(any(not y.startswith('odds_lock:') and y!='exg:uncalibrated' for y in x['issues']) for x in relevant),
            candidates=updated)
(root/'price-review.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
strict=[row for row in csv.DictReader((daily/'research-candidates.csv').open()) if float(row['probability'])>.70]
with (root/'strict-research-candidates.csv').open('w',newline='') as h:
 fields=['event','TRT','home','away','market','model','probability','decision','verified_quotes','first_open_condition']
 w=csv.DictWriter(h,fieldnames=fields,lineterminator='\n');w.writeheader()
 for row in strict:
    item=index[row['event'],row['market']]
    odds=item['verified_quotes']
    w.writerow({**row,'verified_quotes':odds,'first_open_condition':
      'verified_exact_price_missing' if not json.loads(odds) else item['issues'].split(';')[0]})
print({k:v for k,v in report.items() if k!='candidates'})
print('strict overall',len(strict),Counter(r['market'] for r in strict))
