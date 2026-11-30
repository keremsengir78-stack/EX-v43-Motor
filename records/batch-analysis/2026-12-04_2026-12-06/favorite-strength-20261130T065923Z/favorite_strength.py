"""Research-only team-strength tilt of the existing independent Poisson model."""
from collections import Counter
from datetime import datetime, time
import json
import math
from pathlib import Path
from statistics import mean
import sys

from ex_engine import distribution
from ex_model_challengers import sigmoid
from ex_performance_v1 import DOMESTIC, History, intensity
from research.btts_independent import CUTOFF, TRT, logit, measure
from run_ex_prospective_pipeline import portable_facts

OUTCOMES = ("home_win", "draw", "away_win")
COEFFICIENTS = tuple(i / 20 for i in range(-10, 11))


def score(features, coefficient):
    home, away, difference = features
    if not coefficient:
        return distribution(home, away)
    total = home + away
    share = sigmoid(logit(home / total) + coefficient * difference)
    # Preserve expected total goals and the existing engine's supported rates.
    lower, upper = max(.05, total - 5), min(5., total - .05)
    left = min(upper, max(lower, total * share))
    return distribution(left, min(5., max(.05, total - left)))


def sample(facts):
    history = History()
    finished = iter(sorted((f for f in facts if f["finished"] and f["score"] is not None),
                           key=lambda f: (f["finished"], f["kickoff"], f["event_id"])))
    prior = next(finished, None)
    for f in sorted(facts, key=lambda f: (f["kickoff"], f["event_id"])):
        before = f["kickoff"]
        while prior and prior["finished"] < before:
            history.update(prior)
            prior = next(finished, None)
        league = DOMESTIC.get(f["competition"])
        if not league or f["score"] is None or not f["finished"] or f["finished"] <= before:
            continue
        home, away = (f["teams"][side] for side in ("home", "away"))
        left = history.form(home, "home", league, before.date())
        right = history.form(away, "away", league, before.date())
        if not left or not right:
            continue
        h = intensity((left[0][0] + right[0][1]) / 2)
        a = intensity((right[0][0] + left[0][1]) / 2)
        diff = history.team_margin[league, home] - history.team_margin[league, away]
        hg, ag = f["score"]
        yield (f, (h, a, diff), 0 if hg > ag else 2 if hg < ag else 1)


def probabilities(grid):
    p = [grid[k] for k in OUTCOMES]
    if abs(sum(p) - 1) > 1e-9:
        raise ValueError("Poisson result probabilities do not sum to one")
    return p


def logloss(p, y):
    return -math.log(max(1e-15, p[y]))


def wilson(successes, n):
    if not n:
        return None
    z = 1.959963984540054
    p = successes / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n))/den
    half = z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/den
    return [max(0, center-half), min(1, center+half)]


def evaluate(rows, key):
    pairs = [(r[key], r["label"]) for r in rows]
    result = {name: measure([(p[i], int(y == i)) for p, y in pairs])
              for i, name in enumerate(OUTCOMES)}
    for i, name in enumerate(OUTCOMES):
        high_side = [int(y == i) for p,y in pairs if p[i] >= .70]
        result[name]["high_wilson95"] = wilson(sum(high_side),len(high_side))
    result.update(n=len(rows), multiclass_log_loss=mean(logloss(p, y) for p, y in pairs),
                  multiclass_brier=mean(sum((v-(i==y))**2 for i,v in enumerate(p)) for p,y in pairs))
    high = [(p[i], int(y == i)) for p,y in pairs for i in (0,2) if p[i] >= .70]
    result["high_win"] = {"n":len(high),"coverage":len(high)/len(rows),
                          "mean_p":mean(p for p,y in high) if high else None,
                          "actual":mean(y for p,y in high) if high else None,
                          "wilson95":wilson(sum(y for _,y in high),len(high))}
    return result


def development(facts):
    records = list(sample(facts))
    days = sorted({r[0]["kickoff"].astimezone(TRT).date() for r in records})
    cut = datetime.combine(days[int(len(days)*.7)], time(), TRT)
    train = [r for r in records if r[0]["kickoff"] < cut and r[0]["finished"] < cut]
    validation = [r for r in records if r[0]["kickoff"] >= cut]
    if min(len(train),len(validation))<30:
        raise ValueError("insufficient chronological development data")
    train_loss = {b:mean(logloss(probabilities(score(x,b)),y) for _,x,y in train) for b in COEFFICIENTS}
    penalties = (0,.025,.1)
    fits = {penalty:min(COEFFICIENTS, key=lambda b:(train_loss[b]+penalty*b*b,abs(b)))
            for penalty in penalties}
    val_loss = {b:mean(logloss(probabilities(score(x,b)),y) for _,x,y in validation)
                for b in set(fits.values())}
    chosen = min(fits.values(),key=lambda b:(val_loss[b],abs(b)))
    rows = [dict(event_id=f["event_id"],kickoff=f["kickoff"],competition=f["competition"],
                 features=x,label=y,reference=probabilities(score(x,0)),
                 candidate=probabilities(score(x,chosen))) for f,x,y in validation]
    return {"training_n":len(train),"validation_n":len(validation),"validation_start":cut,
            "training_last":max(f["kickoff"] for f,_,_ in train),
            "validation_last":max(f["kickoff"] for f,_,_ in validation),
            "training_penalty_fits":fits,"validation_selection_loss":val_loss,"coefficient":chosen,
            "independent_test":False,
            "reference":evaluate(rows,"reference"),"candidate":evaluate(rows,"candidate")}, rows


if __name__ == "__main__":
    facts_path, directory = map(Path,sys.argv[1:])
    data = [r for r in portable_facts(facts_path) if r["kickoff"] < CUTOFF and
            r["finished"] and r["finished"] < CUTOFF and r["competition"] in DOMESTIC]
    result, records = development(data)
    import hashlib
    result["facts_sha256"] = hashlib.sha256(facts_path.read_bytes()).hexdigest()
    for name,value in (("development",result),("validation",records)):
        (directory/f"{name}.json").write_text(json.dumps(value,indent=2,default=str)+"\n")
