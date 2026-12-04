"""Reconstruct score-form provenance at each of the two sealed input cuts."""
import collections
import json
import sys
from pathlib import Path

from ex_engine import form_sample_rows
from ex_history_archive import utc
from ex_leagues import season_bounds
from ex_rolling_scoreboards import archived_domestic_boards, scoreboard_facts
from run_ex_prospective_pipeline import portable_facts

base, first_path, delta_path = map(Path,sys.argv[1:])
first = json.loads(first_path.read_bytes())
delta = json.loads(delta_path.read_bytes())
facts = portable_facts(base/'historical-facts/15008847334/historical-facts.jsonl')
old_targets = {r['event_id'] for r in first['fixtures']}
form_leagues = tuple(dict.fromkeys(r['league'] for r in delta['fixtures'] if r['coverage_update']))
output = {}
for updated in (False, True):
    cut = utc((delta if updated else first)['cutoff'])
    conflicts = set()
    baseline = {r['event_id']:r for r in facts if r['finished'] and r['score'] is not None
                and r['kickoff']<r['finished']<cut and r['captured_at']<cut
                and (not updated or r['event_id'] not in old_targets)}
    additions = []
    if updated:
        additions.extend(archived_domestic_boards(base/'ucl-domestic-research/15001384807',cut,form_leagues))
    additions.extend(scoreboard_facts(base/'weekly-capacity',cut,conflicts=conflicts))
    for row in additions:
        event=row['event_id']
        if updated and event in old_targets:
            continue
        old=baseline.get(event)
        if old and any(row[k]!=old[k] for k in ('kickoff','teams','competition','score')):
            conflicts.add(event)
        baseline.setdefault(event,row)
    groups=collections.defaultdict(list)
    for event in baseline.keys()-conflicts:
        r=baseline[event]
        h,a=(r['teams'][s] for s in ('home','away'))
        match=dict(source_sha256=r['source_sha256'], observed_at=r['captured_at'].isoformat(),
                   event_id=event,date=r['kickoff'].date(),league=r['competition'],home=h,away=a,
                   kickoff=r['kickoff'].isoformat())
        for team in (h,a):
            groups[r['competition'],team].append(match)
    for r in delta['fixtures']:
        if bool(r['coverage_update'])!=updated:
            continue
        day=utc(r['kickoff']).date()
        history={}
        for side,team in r['teams'].items():
            raw=groups[r['competition'],team]
            windows=form_sample_rows(raw,team,side,day,r['competition'],*season_bounds(r['league'],day))
            keys=('venue5','venue10','current_season','previous_season_venue')
            history[side]=dict(team_id=team,counts=dict(zip(keys,map(len,windows))),
                source_scope='ARCHIVED_ESPN_SCORE_FORM_RESEARCH', original_input_cutoff=cut.isoformat(),
                windows={key:[{k:e[k] for k in ('event_id','source_sha256','observed_at','kickoff')}
                              for e in games] for key,games in zip(keys,windows)})
        output[r['event_id']]=history
print(json.dumps(output,indent=2))
