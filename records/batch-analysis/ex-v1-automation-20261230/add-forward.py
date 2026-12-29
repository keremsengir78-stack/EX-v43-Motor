"""Apply the sealed December 9 coefficients to previously uncovered live events."""
from collections import defaultdict
from datetime import UTC,datetime,timedelta
from hashlib import sha256
import json,math,runpy,sys
from pathlib import Path

from ex_history_archive import utc
from research.performance_v1_approval import sealed_predictions
from research.prematch_evidence_review import sealed_file
from research.settle_v1_calibration_arms import read_arms

root,daily,output = map(Path,sys.argv[1:])
old_goal=root/"v1-fast-strategy-20261209"
old_result=root/"v1-match-results-strategy-20261209"
prior=root/"ex-v1-automation-20261210"
now=datetime.now(UTC)
known,_=read_arms([old_goal,old_result,prior/"forward-goals",prior/"forward-result",*(root/"ex-v1-automation-20261211"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261213"/"weekend-addition").glob("forward-*"),*(root/"ex-v1-automation-20261217"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261218"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261219"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261220"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261221"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261225"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261226"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261227"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261228"/"addition").glob("forward-*"),*(root/"ex-v1-automation-20261229"/"addition").glob("forward-*")],now)
p=sealed_predictions(daily,[],now)
fresh={r["event_id"]:r for r in sealed_file(daily,"report.json")["fixtures"]}
goals=runpy.run_path(str(old_goal/"compare.py"))
result=runpy.run_path(str(old_result/"compare.py"))
prices,audit=goals["load_prices"]([daily],[])
gcoef={m:r["forward_coefficients"] for m,r in sealed_file(old_goal,"report.json")["markets"].items()}
rcoef=sealed_file(old_result,"report.json")["forward_models"]
output.mkdir(exist_ok=True)
rows_g,rows_r=[],[]
def score(prob, q):
    return {"probability":prob,"at_least_70":prob>=.70,"ex_d":prob-1/q["decimal_odds"] if q else None}
for event, info in fresh.items():
    if event in known or (event,"MS1") not in p:
        continue
    home=p[event,"MS1"]
    if not now < utc(home["kickoff_at"]) <= now+timedelta(hours=48):
        continue
    for market, methods in gcoef.items():
        if (event,market) not in p:
            continue
        row=p[event,market]
        quote=goals["priced_quote"](row,prices,now)
        rows_g.append({**row,"teams_display":info["names"],"quote":quote,
                       "scores":{m:score(goals["estimate"](row,m,beta),quote) for m,beta in methods.items()}})
    away=p.get((event,"MS2"))
    if away and all(home[k]==away[k] for k in ("sealed_at","kickoff_at","competition","teams")):
        base={k:home[k] for k in ("fixture_id","kickoff_at","competition","teams","sealed_at")}
        raw=result["distribution"](home["weighted_score"],away["weighted_score"])
        quotes={m:goals["priced_quote"]({**base,"market":m},prices,now) for m in ("MS1","MS2")}
        estimates={}
        for method,beta in rcoef.items():
            values=result["probabilities"](raw,tuple(beta))
            assert math.isclose(sum(values),1,abs_tol=1e-12)
            estimates[method]={m:score(pct,quotes.get(m)) for m,pct in zip(("MS1","MSX","MS2"),values,strict=True)}
        rows_r.append({**base,"names":info["names"],"raw":raw,"quotes":quotes,"scores":estimates})
stamp=datetime.now(UTC)
for folder,rows,source in (("forward-goals",rows_g,old_goal),("forward-results",rows_r,old_result)):
    assert all(stamp<utc(r["kickoff_at"]) for r in rows)
    dest=output/folder
    dest.mkdir()
    report={"scope":"RESEARCH_ONLY","cutoff":now.isoformat(),"source_report_sha256":sha256((source/"report.json").read_bytes()).hexdigest(),
            "price_input":audit,"unique_matches":len({r["fixture_id"] for r in rows}),"estimates":len(rows),
            "model_policy":"REUSE_9_DECEMBER_COEFFICIENTS","production_approved":False}
    for name,value in (("report.json",report),("forward.json",rows)):
        (dest/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n")
    digest={name:sha256((dest/name).read_bytes()).hexdigest() for name in ("report.json","forward.json")}
    (dest/"seal.json").write_text(json.dumps({"sealed_at":stamp.isoformat(),"sha256":digest},indent=2)+"\n")
print("New goal rows",len(rows_g),"new 1X2 matches",len(rows_r))
