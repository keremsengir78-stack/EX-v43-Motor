"""Cross-check exact official event identity and regulation results for the sealed matchday."""
import csv,json,re,sys
from datetime import datetime,UTC
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from collections import Counter
from ex_history_archive import utc
from ex_cross_verify import norm

source, out = map(Path,sys.argv[1:])
old=Path("records/batch-analysis/uel-uecl-dec10-completion-20261210")
prior=json.loads((old/"report.json").read_bytes())
meta=json.loads((source/"sources.json").read_bytes())
articles=json.loads((source/"articles.json").read_bytes())
class Options(HTMLParser):
    def __init__(self,mid):
        super().__init__(); self.mid=mid; self.matches=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k!="data-options" or not v or self.mid not in v:
                continue
            try: m=json.loads(v).get("match") or {}
            except (ValueError,AttributeError): continue
            if m.get("id")==self.mid and "homeTeam" in m and "awayTeam" in m:
                self.matches.append(m)

provider={}
official_scores={}
original=[]
for league in ("UEL","UECL"):
    original.extend(csv.DictReader((old/f"{league}-markets.csv").open()))
    for e in json.loads((source/"raw"/league).read_bytes())["events"]:
        provider[e["id"]]=e
    raw=(source/f"official-{league}").read_text()
    block=re.split(r"<h2\b",raw.split("Thursday 10 December 2026</b>",1)[1],maxsplit=1)[0]
    for mid,label in re.findall(r'/match/(\d+)--[^"]+"[^>]*>([^<]+)</a>',block):
        m=re.fullmatch(r"(.+?) (\d{1,2})-(\d{1,2}) (.+)",unescape(label).strip())
        if m:
            assert mid not in official_scores
            official_scores[mid]=(league,(m[1],m[4]),(int(m[2]),int(m[3])))
assert len(provider)==len(official_scores)==36
outcomes={}
unique={r["event"]:r for r in original}
for event,info in prior["official"].items():
    r=unique[event]
    mid=info["uefa_id"]
    league,names,official=official_scores[mid]
    assert league==r["league"]
    board=provider[event]
    competition,=board["competitions"]
    by_side={x["homeAway"]:x for x in competition["competitors"]}
    p=Options(mid)
    raw=(source/"raw"/event).read_bytes()
    assert sha256(raw).hexdigest()==meta[event]["sha256"]
    p.feed(raw.decode())
    models={}
    for m in p.matches:
        teams=tuple(m[s]["id"] for s in ("homeTeam","awayTeam"))
        models[(m["status"],m["kickOffTime"]["dateTime"],teams)]=m
    match=next(iter(models.values())) if len(models)==1 else None
    result={"event":event,"official_event":mid,"league":league,"names":[r["home"],r["away"]],
            "status":"PENDING","official_score":official,"raw_source":meta[event],
            "official_score_source":articles[league]}
    outcomes[event]=result
    if not match or match["status"]!="Finished":
        result["reason"]="OFFICIAL_FULL_TIME_OR_UNIQUE_EVENT_MISSING"
        continue
    result["uefa_team_ids"]=[match[s]["id"] for s in ("homeTeam","awayTeam")]
    result["kickoff_utc"]=match["kickOffTime"]["dateTime"]
    result["full_time_at"]=match.get("fullTimeAt")
    result["provider_team_ids"]=[by_side[s]["team"]["id"] for s in ("home","away")]
    if (result["provider_team_ids"]!=[r["home_id"],r["away_id"]]
        or utc(board["date"])!=utc(result["kickoff_utc"])
        or datetime.fromisoformat(r["kickoff_trt"])!=utc(result["kickoff_utc"])):
        result["reason"]="TEAM_DIRECTION_OR_TIME_CONFLICT"
        continue
    # Both official publications must preserve home/away identity.
    aliases=[]
    for side,label in zip(("homeTeam","awayTeam"),names,strict=True):
        choices={norm(str(match[side].get(k,""))) for k in ("displayName","displayNameShort","displayOfficialName","internationalName")}
        aliases.append(norm(label) in choices)
    if not all(aliases):
        result["reason"]="OFFICIAL_TEAM_LABEL_MISMATCH"
        continue
    status=board["status"]["type"]
    if status["name"]!="STATUS_FULL_TIME" or status["completed"] is not True:
        result["reason"]="PROVIDER_REGULATION_STATUS_UNVERIFIED"
        continue
    provider_score=tuple(int(by_side[s]["score"]) for s in ("home","away"))
    result["provider_score"]=provider_score
    if provider_score!=official:
        result["reason"]="REGULATION_SCORE_CONFLICT"
        continue
    result["status"]="VERIFIED_FOR_RESEARCH_RESULT_AUDIT"
from ex_historical_features import market_labels
stats=Counter()
for r in original:
    v=outcomes[r["event"]]
    r["result_status"]=v["status"]
    r["regulation_score"]="-".join(map(str,v["official_score"])) if v["status"].startswith("VERIFIED") else ""
    r["realized"]=market_labels(*v["official_score"])[r["market"]] if r["regulation_score"] else ""
    for method in ("main_original","short"):
        if r[method] and r["regulation_score"]:
            stats[method+"_settled_markets"]+=1
            if float(r[method])>.70:
                stats[method+"_high"]+=1
                stats[method+"_high_hits"]+=r["realized"]
with (out/"market-results.csv").open("w",newline="") as h:
    w=csv.DictWriter(h,list(original[0]),lineterminator="\n");w.writeheader();w.writerows(original)
report={"cutoff_utc":datetime.now(UTC).isoformat(),"fixtures":36,"by_league":{k:dict(Counter(v["status"] for v in outcomes.values() if v["league"]==k)) for k in ("UEL","UECL")},
        "research_performance":stats,"outcomes":outcomes,"new_forecast_seals":0,"production_samples_added":0}
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
print(report["by_league"],stats,Counter(v.get("reason") for v in outcomes.values()))
