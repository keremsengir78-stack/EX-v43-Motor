import json,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from ex_history_archive import HistoryArchive,utc
from ex_cup_team_history import schedule_facts,DOMESTIC_SLUGS
from ex_leagues import CALENDAR_YEAR_LEAGUES,season_bounds
from ex_espn_provider import ESPN_LEAGUES
from ex_history_sources import ESPN
p=Path(sys.argv[1]); data=json.loads((p/'report.json').read_bytes())
rmap={v:k for k,v in ESPN_LEAGUES.items() if k in DOMESTIC_SLUGS}
targets={}
for row in data['form']:
 league=rmap[row['league']]; cur,prev=season_bounds(league,utc(row['prematch_cut']).date()); row['local_league']=league
 row['seasons']=[s.year for s in (cur,prev)]
 for season in row['seasons']:targets[(league,row['team'],season)]=None
def fetch(key):
 league,t,s=key
 url=f'{ESPN}/{DOMESTIC_SLUGS[league]}/teams/{t}/schedule?season={s}'
 a=HistoryArchive(p/'schedule-strict'/f'{league}-{t}-{s}',1)
 def parse(raw,stamp):
  data=json.loads(raw)
  if 'requestedSeason' not in data and data.get('events')==[] and data.get('team',{}).get('id')==t:
   return {'state':'EMPTY_NO_SEASON_ATTESTATION','rows':[]}
  return {'state':'VALID_SEASON_SCHEMA','rows':schedule_facts(raw,stamp,t,league,s)}
 try:
  records,meta=a.get(url,parse)
  return key,(records["rows"] if records["state"]=="VALID_SEASON_SCHEMA" else None,{**meta,"state":records["state"]})
 except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:return key,(None,{'url':url,'error':str(e)})
with ThreadPoolExecutor(max_workers=8) as pool: captures=dict(pool.map(fetch,targets))
for r in data['form']:
 src=[captures[(r['local_league'],r['team'],s)] for s in r['seasons']]
 if r['window']=='previous_season_venue':src=src[1:]
 cut=utc(r['prematch_cut']); verified={}
 for records,_ in src:
  for match in records or []:
   if match['teams'][r['side']]==r['team'] and match['kickoff']+timedelta(minutes=90)<cut:
    verified[match['event_id']]=match
 known=set(r['eligible_ids'])
 r['provider_schedule_sources']=[meta for _,meta in src]
 r['new_schedule_candidates']=[m for e,m in verified.items() if e not in known]
 r['current_provider_window_count']=len(set(verified)|known)
 r['window_status']='SOURCE_ACCESS_OR_SCHEMA_UNRESOLVED' if any(rows is None for rows,_ in src) else (
  'FULL_ONLY_IN_LATER_CAPTURE' if r['current_provider_window_count']>=(10 if r['window']=='venue_last10' else 1) else 'INSUFFICIENT_IN_PROVIDER_RESPONSE')
data['schedule_windows']=dict(Counter(r['window_status'] for r in data['form']))
data['schedule_requests']=len(captures)
data['schedule_success']=sum(rs is not None for rs,_ in captures.values())
data['accepted_form_recoveries']=0
(p/'report.json').write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str)+'\n')
