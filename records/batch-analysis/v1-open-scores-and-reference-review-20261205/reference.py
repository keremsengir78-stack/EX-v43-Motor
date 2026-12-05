import collections,json
from pathlib import Path

from ex_history_archive import utc
from ex_leagues import APPROVED_LEAGUES
from research.prematch_evidence_review import sealed_file
from research.v1_reference_reconstruction import RULE_VERSION, reference_replay_status

p=Path(__file__).parent
base=sealed_file(Path('/tmp/ex-v1-forward'),'report.json')
delta=sealed_file(Path('/tmp/ex-v1-form'),'report.json')
freeze='2026-12-04T13:42:53+00:00'
events={r['fixture_id']:r for r in json.loads((p/'events.json').read_bytes())}
statuses=json.loads((p/'status.json').read_bytes())
source_cuts={r['event_id']:base['cutoff'] for r in base['fixtures'] if r['performance_v1']}
source_cuts.update({r['event_id']:delta['cutoff'] for r in delta['fixtures']
                  if (r['coverage_update'] or {}).get('model')=='PERFORMANCE-V1'})
reasons=collections.Counter()
by_event=[]
for event,row in events.items():
 if row['reference_probability'] is not None:
    continue
 cutoff=source_cuts.get(event)
 if cutoff is None:
    # A seal that already predates the policy is an upper bound on its forecast cutoff.
    assert utc(row['sealed_at']) <= utc(freeze)
    cutoff=row['sealed_at']
 count=base['reference_train_counts'].get(APPROVED_LEAGUES[row['competition']][1],0)
 outcome=reference_replay_status(cutoff,freeze_at=freeze,training_count=count)
 reasons[outcome]+=1
 by_event.append(dict(event=event,league=row['competition'],sealed_at=row['sealed_at'],
                      cutoff_or_upper_bound=cutoff,training_count=count,status=outcome))
assert len(by_event)==115 and 'ELIGIBLE_FOR_RESEARCH_RECONSTRUCTION' not in reasons
a={m:{'new_verified_matches':0,'new_paired_train':0,'new_independent_test':0,
        'total_paired_train':1,'total_independent_test':0} for m in ('2.5_UST','KG_VAR','MS1','MS2')}
b={m:{**values,'reconstructed_references':0} for m,values in a.items()}
(p/'reference-comparison.json').write_text(json.dumps(dict(rule=RULE_VERSION,freeze_commit='55cd40e0',
    research_only=True,reasons=reasons,rows=by_event,existing=a,candidate=b,
    unread_github_packages_excluded=149,forecast_updates=0,ex_final=0),indent=2)+'\n')
print(reasons)
