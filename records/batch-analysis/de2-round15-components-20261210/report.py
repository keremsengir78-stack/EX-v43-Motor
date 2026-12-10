from collections import Counter
from datetime import timedelta
import json, sys
from pathlib import Path
from zoneinfo import ZoneInfo
from ex_history_archive import utc

folder, target = map(Path, sys.argv[1:])
trt=ZoneInfo('Europe/Istanbul')
raw=json.loads((folder/'run/report.json').read_bytes())
matches=[]
for path in sorted((folder/'run').glob('*/daily-analysis.json')):
    for row in json.loads(path.read_bytes()):
        fixture=row['fixture']
        kickoff=utc(fixture['kickoff_at']).astimezone(trt)
        if not 11 <= kickoff.day <= 13 or utc(row['as_of']) >= kickoff:
            continue
        eligible=row['live_evidence_window']
        fixture_ok=row['fixture_evidence']['status'] == 'FIXTURE_CROSS_VERIFIED'
        observed=row['observed_inputs']
        gates=row['auto_control_by_market']
        comps=row['production_evidence_status']['components']
        replay=row.get('production_replay') or {}
        certified=(replay.get('inputs') or {}).get('components',{})
        context=row['production_evidence_status']['context']
        market_weights={}
        for market in gates:
            inputs=certified.get(market,{})
            market_weights[market]={k:k in inputs and comps[market]['status']=='EVIDENCE_COMPLETE_UNCALIBRATED' for k in ('team_strength','match_conditions','external_factors')}
        production=row['production_scores']
        gate_issues={issue for gate in gates.values() for issue in gate['issues']}
        first=('LIVE_WINDOW_NOT_OPEN'  if not eligible else
               'LIVE_DFB_FIXTURE_REVIEW' if not fixture_ok else
               'FORM_OR_TUR2_EVIDENCE' if gate_issues & {'historical_samples:incomplete', 'tur2:recompute_mismatch'} else
               'TWO_TEAM_CONTEXT_REVIEW' if context!='CONTEXT_CROSS_VERIFIED' else
               'SIGNED_COMPONENT_REVIEW' if not all(all(x.values()) for x in market_weights.values()) else
               'SEE_PER_MARKET_GATE')
        missing={
            'team_strength':'Fixture-scoped accepted strength values per market, source URL/SHA-256 and observation timestamps for verified venue form and opponent strength.',
            'match_conditions':'Official pre-match notes for both teams identifying absences, suspensions and planned rotation, plus verified completion timestamps for workload/rest.',
            'external_factors':'Verified stadium location, source-timestamped kickoff-hour weather or other admissible external observation and accepted market-level scoring review.',
        }
        matches.append({'event_id':fixture['event_id'],'home':fixture['home'],'away':fixture['away'],
                        'kickoff_trt':kickoff.isoformat(),'live_opens_trt':(kickoff-timedelta(hours=48)).isoformat(),
                        'cutoff_trt':utc(row['as_of']).astimezone(trt).isoformat(),
                        'live_window':eligible,'fixture_status':row['fixture_evidence']['status'],
                        'ingestion':row['production_evidence_status']['ingestion'],'context':context,
                        'weights_accepted_by_market':market_weights,'expected_missing_evidence':missing,
                        'first_open_condition':first,
                        'workload_completed_count':{s:len(x['completion_observations']) for s,x in observed['workload'].items()},
                        'news':observed.get('fresh_team_context'),
                        'league_reference_available':bool((row.get('domestic_research') or {}).get('baseline')),
                        'full_form_windows':not any(issue.startswith('historical_samples:') for issue in gate_issues),
                        'odds_verified':{m:v['price_status']=='VERIFIED_PRICE' for m,v in row['market_values'].items()},
                        'production_scores':production,
                        'market_blockers':{m:v['issues'] for m,v in gates.items()}})
matches.sort(key=lambda m:(m['kickoff_trt'],m['event_id']))
live=[m for m in matches if m['live_window']]
report={'normal_run_started_trt':raw['audit_started_trt'],'normal_run_errors':raw.get('errors'),
        'matches':matches,'live_matches':len(live),'live_markets':4*len(live),
        'after_cutoff_matches':len(matches)-len(live),
        'live_missing_components': {key:sum(not all(values[key] for values in m['weights_accepted_by_market'].values()) for m in live)
                                   for key in ('team_strength','match_conditions','external_factors')},
        'live_first_blockers':dict(Counter(m['first_open_condition'] for m in live)),
        'live_eligible_market_scores':sum(x['status']=='ELIGIBLE_PRECALIBRATION' for m in live for x in m['production_scores'].values())}
target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
