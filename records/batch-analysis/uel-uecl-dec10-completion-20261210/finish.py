from collections import Counter
from datetime import UTC,datetime
from hashlib import sha256
from html import unescape
from pathlib import Path
from zoneinfo import ZoneInfo
import csv,gzip,json,re,sys

from ex_daily_official import UEFA_NEW_CUPS
from ex_decision import MARKETS
from ex_history_archive import utc
from research.short_form_challenger import seal_challenger

b,d=map(Path,sys.argv[1:])
read=lambda p:json.loads(p.read_bytes())
prior=Path("records/batch-analysis/ex-dec10-fresh-20261210")
recover=read(b/"round2-research.json")
fresh=read(b/"fresh/daily-analysis.json")
statuses={e["id"]:e for f in b.glob("status-*.json") for e in read(f)["events"]}
short={x["event_id"]:x for x in read(prior/"short-form-challenger.json")["fixtures"]}
prior_rows={(r["event"],r["market"]):r for r in csv.DictReader((prior/"live-markets.csv").open())}
fixture_maps={
    "UEL": ("401915494","401915500","401915499","401915496","401915495","401915498","401915511","401915497","401915487","401915493","401915488","401915492","401915489","401915486","401915485","401915510","401915490","401915491"),
    "UECL": ("401915737","401915800","401915799","401915736","401915735","401915798","401915734","401915733","401915797","401915796","401915795","401915732","401915794","401915793","401915792","401915630","401915629","401915628"),
}
fixtures={r["fixture"]["event_id"]:r for r in fresh}
source_root=d/"raw"; source_root.mkdir(exist_ok=True)
def preserve(raw):
    digest=sha256(raw).hexdigest()
    for name in (digest+".gz",):
        (source_root/name).write_bytes(gzip.compress(raw,mtime=0))
    return digest
official={}
for league,(path,url) in UEFA_NEW_CUPS.items():
    source=next(s for item in fresh for s in item["fixture_evidence"]["sources"] if s["url"]==url)
    raw=(b/"cache/raw"/source["sha256"]).read_bytes()
    assert preserve(raw)==source["sha256"]
    block=re.split(r"<h2\b",raw.decode().split("Thursday 10 December 2026</b>",1)[1],maxsplit=1)[0]
    rows=re.findall(r'href="([^"]*/'+path+r'/match/(\d+)--[^"]+)"[^>]*>([^<]+)</a>\s*(?:\((\d\d:\d\d)\))?',block)
    assert len(rows)==18 and len(set(x[1] for x in rows))==18
    for event,(url,uid,teams,hour) in zip(fixture_maps[league],rows,strict=True):
        f=fixtures[event]["fixture"]
        assert f["league"]==league
        stamp=datetime.fromisoformat("2026-12-10T"+(hour or "21:00")+":00+01:00")
        assert stamp==utc(f["kickoff_at"])
        official[event]={"uefa_id":uid,"uefa_names":unescape(teams),"uefa_url":url,"document":source,
                         "join":"ENGINE_EXACT" if fixtures[event]["fixture_evidence"]["status"]=="FIXTURE_CROSS_VERIFIED" else "REVIEWED_LABEL_CANDIDATE_ENGINE_PENDING"}
for f in b.glob("status-*.json"):
    preserve(f.read_bytes())
assert set(official)==set(fixtures)==set(statuses)
trt=ZoneInfo("Europe/Istanbul")
stamp=datetime.now(UTC)
new=[]
for event,row in recover["rows"].items():
    f=fixtures[event]["fixture"]
    stat=statuses[event]["status"]["type"]
    if not row.get("markets") or stat["name"]!="STATUS_SCHEDULED" or not utc(recover["cutoff"])<=stamp<utc(f["kickoff_at"]):
        continue
    new.append({**row,"event_id":event,"league":f["league"],"teams":f["team_ids"],"kickoff_at":f["kickoff_at"],
                "observed_at":recover["cutoff"],"sealed_at":stamp.isoformat(),"production_allowed":False,
                "source":"round2-research.json"})
seal_challenger(d,new,stamp)
by_new={r["event_id"]:r for r in new}
market_names={"2.5_UST":"over25","KG_VAR":"btts","MS1":"home_win","MS2":"away_win"}
out=[]
league_counts={}
for league in ("UEL","UECL"):
    subset=[x for x in fresh if x["fixture"]["league"]==league]
    counts=Counter(fixtures=len(subset))
    for item in subset:
        f=item["fixture"]; e=f["event_id"]
        partner=by_new.get(e) or short[e]
        vr=item.get("performance_v1") or {}
        model=vr.get("EX-V43-PERFORMANCE-V1") or {}
        if model:
            assert abs(model["home_win"]+model["draw"]+model["away_win"]-1)<1e-9
        counts["strict_official"]+=official[e]["join"]=="ENGINE_EXACT"
        counts["prior_main"]+=all(prior_rows[e,m]["research_probability"] for m in MARKETS)
        counts["new_short_only"]+=e in by_new
        counts["with_four"]+=bool(model or partner.get("markets"))
        counts["still_open"]+=not bool(model or partner.get("markets"))
        counts["production_seals"]+=sum(v["status"]=="ELIGIBLE_PRECALIBRATION" for v in item["production_scores"].values())
        counts["accepted_context"]+=item["production_evidence_status"]["context"]=="CONTEXT_CROSS_VERIFIED"
        for market in MARKETS:
            prev=prior_rows[e,market]; g=item["auto_control_by_market"][market]
            quote=(item["market_values"].get(market) or {}).get("selected_quote") or {}
            val=float(prev["research_probability"]) if prev["research_probability"] else None
            sec=partner.get("markets",{}).get(market)
            counts["verified_prices"]+=bool(quote)
            counts["PASS"]+=g["status"]=="PASS"
            counts["EX_FINAL"]+=g["ex_final_allowed"] is True
            out.append({"league":league,"event":e,**{k:official[e][k] for k in ("uefa_id","uefa_names","uefa_url","join")},
                        "home_id":f["team_ids"]["home"],"away_id":f["team_ids"]["away"],"home":f["home"],"away":f["away"],
                        "kickoff_trt":utc(f["kickoff_at"]).astimezone(trt).isoformat(),"fixture_state":statuses[e]["status"]["type"]["name"],
                        "market":market,"model":prev["model"] or ("SHORT-FORM-POISSON-V1" if partner.get("markets") else ""),
                        "main_original":val,"main_new":None,"new_short_only":e in by_new,"short":sec,
                        "robust_draw":model.get("draw"),"short_draw":partner.get("draw"),
                        "goal_scenarios":json.dumps(model.get("score_scenarios") or {}),
                        "one_side_three_plus":model.get("one_side_three_plus"),
                        "verified_quote":quote.get("decimal_odds"),"bookmaker":quote.get("bookmaker"),"price_observed_at":quote.get("observed_at"),
                        "price_raw_sha256":quote.get("sha256"),"decision":g["status"],"first_open":next(iter(g["issues"]),None),
                        "all_issues":";".join(g["issues"])})
    league_counts[league]=dict(counts)
assert len(out)==144 and len({(r["event"],r["market"]) for r in out})==144
for league in ("UEL","UECL"):
    rows=[r for r in out if r["league"]==league]
    with (d/f"{league}-markets.csv").open("w",newline="") as h:
        w=csv.DictWriter(h,list(rows[0]),lineterminator="\n"); w.writeheader(); w.writerows(rows)
strong=sorted((r for r in out if max(r["main_original"] or 0,r["short"] or 0)>.70),
              key=lambda r:max(r["main_original"] or 0,r["short"] or 0),reverse=True)
(d/"high-research.json").write_text(json.dumps(strong,ensure_ascii=False,indent=2)+"\n")
bundle={"sealed_at":stamp.isoformat(),"fresh_engine_cutoff":max(x["as_of"] for x in fresh),
        "league_counts":league_counts,"official":official,"new_short":new,
        "high":{"market_union":len(strong),"unique_matches":len({r["event"] for r in strong}),
                "main":sum((r["main_original"] or 0)>.70 for r in strong),"short":sum((r["short"] or 0)>.70 for r in strong),
                "both":sum((r["main_original"] or 0)>.70 and (r["short"] or 0)>.70 for r in strong)},
        "independent_form_new":0,"v1_approved":0,"new_production_seals":sum(x["production_seals"] for x in league_counts.values()),
        "pending_short":{e:r for e,r in recover["rows"].items() if not r.get("markets")}}
(d/"report.json").write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({k:bundle[k] for k in ("league_counts","new_short","high","sealed_at")},ensure_ascii=False))
