import collections,json,hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import urlopen
from ex_history_archive import utc
from ex_history_sources import ESPN,teams
from ex_leagues import APPROVED_LEAGUES
from research.prematch_evidence_review import TRT

p=Path(__file__).parent
data=json.loads((p/'events.json').read_bytes())
events={r['fixture_id']:r for r in data}
approved_event='401875522'
groups=collections.defaultdict(list)
for e,r in events.items():
 if e!=approved_event:groups[r['competition'],utc(r['kickoff_at']).date()].append(r)
order=sorted(groups,key=lambda key:(not any(r['reference_probability'] is not None for r in groups[key]),key))
def check(key):
 league,day=key
 slug=APPROVED_LEAGUES[league][1]
 url=f'{ESPN}/{slug}/scoreboard?dates={day:%Y%m%d}'
 try:
    with urlopen(url,timeout=8) as f: raw=f.read()
    at=datetime.now(timezone.utc).isoformat()
    d=json.loads(raw)
    if {x['slug'] for x in d['leagues']}!={slug} or len(d['events'])>=25:
       raise ValueError('incorrect or potentially truncated board')
    sha=hashlib.sha256(raw).hexdigest()
    (p/sha).write_bytes(raw)
    return (key,{x['id']:x for x in d['events']},dict(url=url,retrieved_at=at,sha256=sha))
 except (OSError,ValueError,KeyError) as exc:
    return (key,{},dict(url=url,error=str(exc)))
out=[]
boards=[]
with ThreadPoolExecutor(max_workers=8) as pool:
 for key,index,source in pool.map(check,order):
  boards.append(source)
  for row in groups[key]:
    event=row['fixture_id']
    match=index.get(event)
    state='UNVERIFIED_BOARD_OR_IDENTITY'
    provider_state=None
    if match and len(match['competitions'])==1:
      f=match['competitions'][0]
      if (f['id']==event and utc(f['date'])==utc(match['date'])==utc(row['kickoff_at'])
          and teams(f)==row['teams']):
       status=match['status']['type']
       provider_state=status['name']
       if status['name']=='STATUS_FULL_TIME' and status.get('completed') is True:
          state='FINISHED_OFFICIAL_CONFIRMATION_PENDING'
       elif status['name'] in ('STATUS_POSTPONED','STATUS_CANCELED','STATUS_CANCELLED','STATUS_ABANDONED'):
          state=status['name']
       elif status['state'] in ('pre','in'):
          state='NOT_FINISHED'
    out.append(dict(event=event,league=row['competition'],kickoff_at=row['kickoff_at'],state=state,
                    provider_state=provider_state,has_sealed_reference=row['reference_probability'] is not None,source=source))
counts=collections.Counter(x['state'] for x in out)
ref=collections.Counter(x['state'] for x in out if x['has_sealed_reference'])
assert len(out)==156 and len(events)==157
(p/'status.json').write_text(json.dumps(dict(
 cutoff_trt=datetime.now(timezone.utc).astimezone(TRT).isoformat(), boards=boards,counts=counts,
 sealed_reference_counts=ref,open_fixtures=out,verified_reused=1),indent=2)+'\n')
print(len(boards),sum('error' in b for b in boards),counts,ref)
