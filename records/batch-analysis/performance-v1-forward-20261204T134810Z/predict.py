import csv
import datetime as dt
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from ex_engine import weighted_form
from ex_historical_features import market_labels
from ex_history_archive import utc
from ex_leagues import APPROVED_LEAGUES, season_bounds
from ex_model_challengers import date_partitions
from ex_performance_v1 import CANDIDATE, DOMESTIC, KEYS, History, forecast, replay
from ex_rolling_scoreboards import scoreboard_facts
from run_ex_prematch_archive import prematch_fixtures
from run_ex_prospective_pipeline import portable_facts

root, facts_file, weekly = map(Path, sys.argv[1:])
clock = lambda: dt.datetime.now(dt.timezone.utc)
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(facts_file) == '78e80322891034a27a97661caf7f6afcfcd657097c262bb5c798ab210a12aa00'
setting = (0., .5, 0., 1.)
horizon = dt.timedelta(hours=96)
istanbul = ZoneInfo('Europe/Istanbul')
cut = clock()
facts = [r for r in portable_facts(facts_file) if r['score'] is not None and
         r['finished'] and r['kickoff'] < r['finished']]
targets = [{k:r[k] for k in ('event_id','competition','kickoff','teams')} for r in facts]
common = None
for days in (0, 7):
    dataset = [{**r,'finished':r['finished']+dt.timedelta(days=days)} for r in facts]
    eligible = {r['event_id'] for r, _ in replay(dataset, targets)}
    common = eligible if common is None else common & eligible
train, valid, _ = date_partitions([(r['kickoff'].date(),r,None) for r in facts if r['event_id'] in common])
train = [r for _,r,_ in train if r['finished'] < min(x[1]['kickoff'] for x in valid)]
assert len(train) == 244
samples = defaultdict(list)
for r in train:
    samples[r['competition']].append(market_labels(*r['score']))
reference = {key:{m:mean(y[m] for y in rows) for m in KEYS}
             for key,rows in samples.items() if len(rows)>=30}

conflicts = set()
history = {r['event_id']:r for r in facts if r['finished'] < cut and r['captured_at'] < cut}
for row in scoreboard_facts(weekly, cut, conflicts=conflicts):
    old = history.get(row['event_id'])
    if old and any(old[k]!=row[k] for k in ('competition','teams','kickoff','score')):
        conflicts.add(row['event_id'])
    history.setdefault(row['event_id'],row)
state = History()
for row in sorted((r for e,r in history.items() if e not in conflicts),
                  key=lambda r:(r['finished'],r['kickoff'],r['event_id'])):
    state.update(row)
rows = {}
excluded = Counter()
sources = json.loads((root/'raw/sources.json').read_text())
for board in sources:
    if 'error' in board:
        continue
    raw = (root/'raw'/f"{board['sha256']}.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == board['sha256']
    day = dt.date.fromisoformat(board['day'])
    seen = utc(board['observed_at'])
    raw_by_id = {e['id']:e for e in json.loads(raw)['events']}
    for event,kickoff,sides in prematch_fixtures(raw,seen,day,board['slug'],horizon):
        meta = raw_by_id[event]
        if not cut < kickoff <= cut+horizon or meta['status']['type']['name'] != 'STATUS_SCHEDULED':
            excluded[meta['status']['type']['name']] += 1
            continue
        names = {s['homeAway']:s['team']['displayName'] for s in meta['competitions'][0]['competitors']}
        target = dict(event_id=event,kickoff=kickoff,teams=sides,competition=board['slug'])
        reasons = []
        features = state.features(target)
        if features is None:
            for side,team in sides.items():
                league = DOMESTIC.get(board['slug']) or state.league(team,day,allow_support=True)
                if not league:
                    reasons.append(f'{side}:missing_or_ambiguous_domestic_league')
                    continue
                _, audit = weighted_form(state.games[league,team],team,side,day,league,*season_bounds(league,day))
                counts = audit['counts']
                for label,n,min_n in zip(('venue5','venue10','season','previous_season_venue'),counts,(5,10,1,1),strict=True):
                    if n<min_n:
                        reasons.append(f'{side}:{label}={n}/{min_n}')
            if not reasons:
                reasons.append('incomplete_team_form_windows')
        model = None
        if features is not None:
            _, predicted = forecast(features,setting)
            model = {m:predicted[k] for m,k in KEYS.items()}
            assert all(0<=p<=1 for p in model.values())
        if event in rows:
            raise ValueError(f'duplicate fixture {event}')
        rows[event] = dict(**target,names=names,league=board['league'],source_sha256=board['sha256'],
                           observed_at=board['observed_at'],performance_v1=model,
                           league_reference=reference.get(board['slug']),form_missing=reasons,
                           reference_missing=None if board['slug'] in reference else 'frozen_training_league_n_below_30',
                           production='NOT_EVALUATED_RESEARCH_BATCH')
seal = clock()
active = sorted((r for r in rows.values() if r['kickoff']>seal), key=lambda r:(r['kickoff'],r['event_id']))
assert active
for r in active:
    r['kickoff_trt'] = r['kickoff'].astimezone(istanbul).isoformat()
    r['kickoff'] = r['kickoff'].isoformat()
    assert utc(r['observed_at']) < seal < utc(r['kickoff'])
totals = {key:dict(fixtures=0,v1=0,reference=0,paired=0) for key in APPROVED_LEAGUES}
candidates = []
for r in active:
    counts = totals[r['league']]
    counts['fixtures']+=1
    counts['v1']+=r['performance_v1'] is not None
    counts['reference']+=r['league_reference'] is not None
    counts['paired']+=all(r[k] is not None for k in ('performance_v1','league_reference'))
    for method in ('performance_v1','league_reference'):
        for m,p in (r[method] or {}).items():
            if p>=.70:
                candidates.append(dict(event_id=r['event_id'],market=m,probability=p,method=method))
report = dict(kind='PROSPECTIVE_RESEARCH',model=CANDIDATE,settings=setting,
              source_backtest='55cd40e0',facts_sha256=digest(facts_file),
              history_events=len(history.keys()-conflicts),weekly_conflicts=len(conflicts),
              reference_train_counts={k:len(v) for k,v in samples.items()},cutoff=cut.isoformat(),sealed_at=seal.isoformat(),
              sealed_trt=seal.astimezone(istanbul).isoformat(),source_errors=[r for r in sources if 'error' in r],
              excluded=excluded,expired_during_run=len(rows)-len(active),leagues=totals,fixtures=active,
              candidates=sorted(candidates,key=lambda r:-r['probability']),verified_outcomes=0,
              exg_approved=0,ex_final_published=0)
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
with (root/'markets.csv').open('w',newline='') as handle:
    writer=csv.writer(handle)
    writer.writerow(('kickoff_trt','league','event_id','home','away','market','performance_v1','league_reference','v1_missing','reference_missing','production'))
    for r in active:
        for m in KEYS:
            writer.writerow((r['kickoff_trt'],r['league'],r['event_id'],r['names']['home'],r['names']['away'],m,
                             (r['performance_v1'] or {}).get(m),(r['league_reference'] or {}).get(m),
                             '|'.join(r['form_missing']),r['reference_missing'],r['production']))
files=[root/'report.json',root/'markets.csv',root/'collect.py',root/'predict.py',root/'raw/sources.json']
(root/'seal.json').write_text(json.dumps(dict(kind=report['kind'],sealed_at=seal.isoformat(),
    sha256={str(p.relative_to(root)):digest(p) for p in files}),indent=2)+'\n')
print(seal.isoformat(),len(active),totals,len(candidates),len(report['source_errors']))
