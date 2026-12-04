"""Retrospective final-score replay with a paired seven-day blackout."""
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
from statistics import mean

from ex_historical_features import market_labels
from ex_model_challengers import date_partitions
from ex_performance_v1 import KEYS, CANDIDATE, forecast, replay
from run_ex_prospective_pipeline import portable_facts

facts = [r for r in portable_facts(Path(sys.argv[1]))
         if r["score"] is not None and r["finished"] and r["kickoff"] < r["finished"]]
facts.sort(key=lambda r: (r["kickoff"], r["event_id"]))
labels_by_event = {r["event_id"]: market_labels(*r["score"]) for r in facts}
targets = [{k: r[k] for k in ("event_id", "competition", "teams", "kickoff")} for r in facts]
target_index = {r["event_id"]: r for r in targets}
source = [{k: r[k] for k in ("event_id", "competition", "teams", "kickoff", "score", "finished")}
          for r in facts]
features = {days: {r["event_id"]: x for r, x in replay(
    [{**r, "finished": r["finished"]+timedelta(days=days)} for r in source], targets)}
    for days in (0, 7)}
common = [(r["kickoff"].date(), r, None) for r in facts if all(
    r["event_id"] in group for group in features.values())]
train, valid, test = date_partitions(common)
validation_start = min(row[1]["kickoff"] for row in valid)
test_start = min(row[1]["kickoff"] for row in test)
train = [x for x in train if x[1]["finished"] < validation_start]
valid = [x for x in valid if x[1]["finished"] < test_start]
league_training = defaultdict(list)
for _, r, _ in train:
    league_training[r["competition"]].append(labels_by_event[r["event_id"]])
reference = {lg:{m:mean(r[m] for r in ys) for m in KEYS}
             for lg,ys in league_training.items() if len(ys)>=30}
test = [x for x in test if x[1]["competition"] in reference]
assert test and max(x[1]["finished"] for x in train)<validation_start
assert max(x[1]["finished"] for x in valid)<test_start
assert len({x[1]["event_id"] for x in test})==len(test)
scenarios={}
predictions={}
for g, fx in features.items():
    actual = sum(sum(r['score']) for _,r,_ in train)
    expected = sum(sum(pair[0])/2 for _,r,_ in train for pair in fx[r['event_id']][:2])
    scale = max(.8,min(1.2,actual/expected))
    settings = [(strength, shrink, rho, s) for strength in (0.,.5,1.) for shrink in (.5,1.)
                for rho in (0.,-.08) for s in sorted({1.,scale})]
    def estimate(part, setting):
        for _,r,_ in part:
            e=r["event_id"]
            _,model=forecast(fx[e],setting)
            yield e,{m:model[k] for m,k in KEYS.items()}
    def loss(setting):
        return mean((p- labels_by_event[e][m])**2 for e,probs in estimate(valid,setting)
                    for m,p in probs.items())
    setting=min(settings,key=loss)
    predictions[g]=dict(estimate(test,setting))
    scenarios[g]={'selected_settings':setting,'training_goal_scale':scale,'validation_brier':loss(setting)}
def measure(ps,ys):
    clipped=[max(1e-12,min(1-1e-12,p)) for p in ps]
    selected=[y for p,y in zip(ps,ys) if p>=.70]
    return dict(n=len(ys),brier=mean((p-y)**2 for p,y in zip(ps,ys)),
                log_loss=-mean(math.log(p if y else 1-p) for p,y in zip(clipped,ys)),
                high_candidates=len(selected),high_hits=sum(selected),high_verified=len(selected))
results={}
for m in KEYS:
    ys=[labels_by_event[r['event_id']][m] for _,r,_ in test]
    ref=measure([reference[r['competition']][m] for _,r,_ in test],ys)
    values={str(g):measure([p[r['event_id']][m] for _,r,_ in test],ys) for g,p in predictions.items()}
    pass_both=[all(values[str(g)][k]<ref[k] for k in ('brier','log_loss')) for g in predictions]
    results[m]={'league_reference':ref,'performance_v1':values,
                'decision':'FORWARD_TEST_WORTHWHILE' if all(pass_both) else 'NO_ROBUST_SUPERIORITY'}
out=Path(sys.argv[2])
out.write_text(json.dumps({'model':CANDIDATE,'cohort':'retrospective final scores, no publication or revision guarantees',
    'finished_archive_rows':len(facts),'feature_counts':{g:len(f) for g,f in features.items()},
    'common_form':len(common),'splits':[len(train),len(valid),len(test)],
    'split_ranges':[[min(x[0] for x in part).isoformat(),max(x[0] for x in part).isoformat()] for part in (train,valid,test)],
    'competition_counts':Counter(r['competition'] for _,r,_ in test),
    'scenarios':scenarios,'markets':results,'production_calibration_examples':0},indent=2)+'\n')
