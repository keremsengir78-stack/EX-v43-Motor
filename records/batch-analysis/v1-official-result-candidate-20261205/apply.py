import collections,hashlib,json
from datetime import datetime,timezone
from pathlib import Path

from ex_history_archive import utc
from ex_history_sources import teams
from research.official_result_candidate import RULE_VERSION, admit, dfb_results

archive=Path('/tmp/tmp.JQeGnzdYGz/records/batch-analysis/v1-open-scores-and-reference-review-20261205')
dfb=Path('evidence/dfb-2026-27-matchday-13')
root=Path(__file__).parent
cut=datetime.now(timezone.utc)
seal=json.loads((archive/'seal.json').read_bytes())
def archived(name):
 raw=(archive/name).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==seal['sha256'][name]
 return json.loads(raw)
events=archived('events.json')
source=archived('status.json')
sealed={r['fixture_id']:r for r in events}
finished=[{**r,'teams':sealed[r['event']]['teams']} for r in source['open_fixtures']
          if r['state']=='FINISHED_OFFICIAL_CONFIRMATION_PENDING']
assert len(finished)==90
metadata=json.loads((dfb/'report.json').read_bytes())
by_id={r['espn_event_id']:r for r in metadata['matches']}
official=list(dfb_results((dfb/'dfb13.html').read_bytes(),metadata['sources']['dfb13.html'],cut))
provider=collections.defaultdict(list)
boards={}
def observations(event,row,stamp,source):
    for f in row['competitions']:
        league=sealed[event]['competition']
        scores={s['homeAway']:str(s.get('score','')) for s in f['competitors']}
        full=f['status']['type'].get('name')=='STATUS_FULL_TIME' and f['status']['type'].get('completed') is True
        score=tuple(int(scores[side]) for side in ('home','away')) if full and all(x.isdecimal() for x in scores.values()) else None
        provider[event].append(dict(league=league,teams=teams(f),kickoff_at=f['date'],score=score,
           provider_event_id=f['id'],observed_at=stamp,source=source))
for row in finished:
 event=row['event']
 if event not in by_id:
    continue
 rec=by_id[event]
 f=dfb/rec['espn_source']
 meta=metadata['sources'][f.name]
 raw=f.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==meta['sha256']
 match=next(x for x in json.loads(raw)['events'] if x['id']==event)
 observations(event,match,meta['captured_at'],meta)
 board=row['source']
 sha=board['sha256']
 if sha not in boards:
    raw=(archive/'raw'/sha).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    boards[sha]={x['id']:x for x in json.loads(raw)['events']}
 observations(event,boards[sha][event],board['retrieved_at'],board)

verdicts=admit(finished,official,provider)
leagues=collections.defaultdict(collections.Counter)
dates=collections.defaultdict(collections.Counter)
for verdict,fixture in zip(verdicts,finished,strict=True):
 event=verdict['event']
 accepted=verdict['status']=='ACCEPTED_OFFICIAL_RESEARCH_ONLY'
 market_rows=[p for p in events if p['fixture_id']==event and utc(p['sealed_at'])<utc(fixture['kickoff_at'])]
 verdict.update(original_v1_matches=accepted and len(market_rows)==4,
                sealed_league_reference=fixture['has_sealed_reference'],provider_observations=provider[event],
                measurement_status='EXCLUDED_UNVERIFIED_MARKET_LIQUIDITY' if accepted else 'EXCLUDED_UNVERIFIED_RESULT')
 counts=dict(targets=1,standard_new_official=0,candidate_new_official=int(accepted),
             matched_v1=int(verdict['original_v1_matches']),
             sealed_reference_pairs=int(accepted and fixture['has_sealed_reference']),
             eligible_liquid_pairs=0)
 leagues[verdict['league']].update(counts)
 dates[f"{verdict['league']} {fixture['kickoff_at'][:10]}"].update(counts)
r=dict(rule=RULE_VERSION,source_lock='486f6f1d',new_external_requests=0,standard_production_changed=False,
       leagues=leagues,dates=dates,verdicts=verdicts,
       measurement_scope='Exclude rows without verified result or documented liquidity; odds alone do not prove liquidity.')
(root/'report.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(leagues,indent=2))
print(collections.Counter(x['status'] for x in verdicts))
