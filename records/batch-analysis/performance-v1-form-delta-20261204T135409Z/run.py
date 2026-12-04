import csv
import datetime as dt
import hashlib
import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from ex_engine import form_sample_rows
from ex_historical_features import market_labels
from ex_history_archive import utc
from ex_history_sources import ESPN, teams
from ex_leagues import APPROVED_LEAGUES, season_bounds
from ex_performance_v1 import DOMESTIC, KEYS, History, forecast
from ex_retrospective import window
from ex_rolling_scoreboards import archived_domestic_boards, scoreboard_facts
from run_ex_prospective_pipeline import portable_facts

root = Path(__file__).parent
old = Path('/tmp/ex-v1-forward')
base = Path('/tmp/ex-history-proof-input')
pack = base/'ucl-domestic-research/15001384807'
clock = lambda: dt.datetime.now(dt.timezone.utc)
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(old/'report.json') == json.loads((old/'seal.json').read_bytes())['sha256']['report.json']
initial = json.loads((old/'report.json').read_bytes())
rows = initial['fixtures']
missing = [r for r in rows if r['performance_v1'] is None]
assert len(rows)==105 and len(missing)==46
priority = {'de.2','nl.2'}
missing.sort(key=lambda r:(r['league'] not in priority,r['kickoff']))
cut = clock()
targets = {r['event_id'] for r in rows}
groups = list(dict.fromkeys((r['competition'],utc(r['kickoff']).date()) for r in missing if utc(r['kickoff'])>cut))
(root/'raw').mkdir(exist_ok=True)

def check(group):
    slug,day = group
    url=f'{ESPN}/{slug}/scoreboard?dates={day:%Y%m%d}'
    try:
        with urlopen(url,timeout=10) as response:
            raw=response.read()
        seen=clock()
        data=json.loads(raw)
        if {x['slug'] for x in data['leagues']} != {slug} or len(data['events'])>=25:
            raise ValueError('incorrect or truncated scoreboard')
        sha=hashlib.sha256(raw).hexdigest()
        (root/'raw'/f'{sha}.json').write_bytes(raw)
        return group,dict(url=url,observed_at=seen.isoformat(),sha256=sha),{x['id']:x for x in data['events']}
    except (OSError,ValueError,KeyError) as error:
        return group,dict(url=url,error=str(error)),{}

with ThreadPoolExecutor(max_workers=8) as pool:
    checks={g:(source,index) for g,source,index in pool.map(check,groups)}
baseline=portable_facts(base/'historical-facts/15008847334/historical-facts.jsonl')
leagues=tuple(dict.fromkeys(r['league'] for r in missing))
conflicts=set()
all_history={}
source_counts=Counter()
for name, dataset in [('historical_facts',baseline),
                      ('domestic_archive',archived_domestic_boards(pack,cut,leagues)),
                      ('weekly_archive',scoreboard_facts(base/'weekly-capacity',cut,conflicts=conflicts))]:
    for r in dataset:
        key=r['event_id']
        if (key in targets or not r['finished'] or r['score'] is None or
            not r['kickoff']<r['finished']<cut or r['captured_at']>=cut):
            continue
        if key in all_history:
            if any(r[k]!=all_history[key][k] for k in ('competition','teams','kickoff','score')):
                conflicts.add(key)
            continue
        source_counts[name]+=1
        all_history[key]=r
history=History()
by_team=defaultdict(list)
labels={}
for event in sorted(all_history.keys()-conflicts,key=lambda e:(all_history[e]['finished'],all_history[e]['kickoff'],e)):
    r=all_history[event]
    history.update(r)
    labels[event]=market_labels(*r['score'])
    for side,team in r['teams'].items():
        by_team[r['competition'],team].append((r['kickoff'],side,r))
for items in by_team.values():
    items.sort(key=lambda x:(x[0],x[2]['event_id']))

new={}
for r in missing:
    event=r['event_id']
    kickoff=utc(r['kickoff'])
    day=kickoff.date()
    source,index=checks.get((r['competition'],day),({},{}))
    match=index.get(event)
    evidence=match['competitions'][0] if match and len(match['competitions'])==1 else None
    eligible=bool(evidence and evidence['id']==event and utc(match['date'])==utc(evidence['date'])==kickoff
                  and teams(evidence)==r['teams'] and match['status']['type']['name']=='STATUS_SCHEDULED'
                  and utc(source['observed_at'])<kickoff)
    entry=dict(model=None, markets=None, status='FIXTURE_RECHECK_UNAVAILABLE', detail=[],
               fixture_evidence=source)
    new[event]=entry
    for side,team in r['teams'].items():
        league=DOMESTIC.get(r['competition'])
        if not league:
            league=history.league(team,day,allow_support=True)
        chunks=form_sample_rows(history.games[league,team],team,side,day,league,*season_bounds(league,day)) if league else [[],[],[],[]]
        count=list(map(len,chunks))
        entry['detail'].append(dict(side=side, team=r['names'][side], team_id=team, league=league,
            counts=count, missing=[label for label,n,m in zip(('venue5','venue10','current_season','previous_season_venue'),count,(5,10,1,1)) if n<m],
            evidence_field='same_league_completed_score_venue_and_kickoff'))
    if not eligible:
        if kickoff<=clock():
            entry['status']='ARCHIVE_ONLY_STARTED'
        elif match:
            entry['status']='FIXTURE_STATUS_OR_IDENTITY_CHANGED'
        continue
    entry['status']='FORM_INCOMPLETE'
    target={**r,'kickoff':kickoff}
    features=history.features(target)
    if features is not None:
        p=forecast(features,tuple(initial['settings']))[1]
        entry.update(model='PERFORMANCE-V1', markets={m:p[k] for m,k in KEYS.items()},status='RESEARCH_ONLY')
        continue
    league=DOMESTIC.get(r['competition'])
    if league:
        season=season_bounds(league,day)[0].year
        forms=[]
        for side,team in r['teams'].items():
            games=[g for g in by_team[r['competition'],team] if g[0]<kickoff and g[2]['season'] is not None]
            forms.append(window(games,labels,side,season)[0])
        if all(forms):
            entry.update(model='Saha-5',markets={m:mean(f[m] for f in forms) for m in KEYS},status='RESEARCH_ONLY')

sealed=clock()
counts={l:Counter(total=0,v1=0,venue5=0,open=0) for l in APPROVED_LEAGUES}
candidates=[]
for r in rows:
    event=r['event_id']
    entry=new.get(event)
    kickoff=utc(r['kickoff'])
    if entry and kickoff<=sealed:
        entry.update(model=None,markets=None,status='ARCHIVE_ONLY_STARTED')
    markets=r['performance_v1'] or (entry or {}).get('markets')
    model='PERFORMANCE-V1' if r['performance_v1'] else (entry or {}).get('model')
    r.update(coverage_update=entry, displayed_model=model, displayed_markets=markets,
             match_time_status='ARCHIVE_ONLY_STARTED' if kickoff<=sealed else 'BEFORE_ORIGINAL_KICKOFF')
    bucket='v1' if model=='PERFORMANCE-V1' else 'venue5' if model=='Saha-5' else 'open'
    counts[r['league']]['total']+=1
    counts[r['league']][bucket]+=1
    if markets and kickoff>sealed and (not entry or entry['status']=='RESEARCH_ONLY'):
        candidates.extend(dict(event_id=event,market=m,probability=p,model=model) for m,p in markets.items() if p>=.70)
report=dict(kind='PROSPECTIVE_RESEARCH_FORM_DELTA',base_commit='cb453c46',base_sha256=digest(old/'report.json'),
    reviewed_missing=len(missing),priority_count=sum(r['league'] in priority for r in missing),
    settings=initial['settings'],cutoff=cut.isoformat(),sealed_at=sealed.isoformat(),
    sealed_trt=sealed.astimezone(ZoneInfo('Europe/Istanbul')).isoformat(),
    history_source_counts=source_counts,history_conflicts=len(conflicts),new_counts=Counter(x['model'] or 'open' for x in new.values()),
    leagues=counts,fixture_sources=[x[0] for x in checks.values()],
    candidates=sorted(candidates,key=lambda x:-x['probability']),fixtures=rows,ex_final_published=0)
(root/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
with (root/'matches.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['TRT','lig','olay','ev','deplasman','model',*KEYS,'durum','eksik_form_ve_kanıt','EX_FINAL'])
    for r in rows:
        entry=r['coverage_update'] or {}
        w.writerow([r['kickoff_trt'],r['league'],r['event_id'],r['names']['home'],r['names']['away'],r['displayed_model'],
                    *((r['displayed_markets'] or {}).get(m) for m in KEYS),
                    entry.get('status',r['match_time_status']),
                    json.dumps([d for d in entry.get('detail',[]) if d['missing']],ensure_ascii=False),'NOT_PUBLISHED'])
files=[root/'report.json',root/'matches.csv',root/'run.py',*sorted((root/'raw').glob('*.json'))]
(root/'seal.json').write_text(json.dumps(dict(sealed_at=sealed.isoformat(),sha256={str(p.relative_to(root)):digest(p) for p in files}),indent=2)+'\n')
print(report['sealed_trt'], report['new_counts'], counts,source_counts,len(conflicts),len(candidates))
