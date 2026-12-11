"""Assemble full matchday tables from the normal sealed daily-v1 output."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import sha256
import json, sys
from pathlib import Path
from zoneinfo import ZoneInfo
from ex_performance_v1 import replay, forecast, KEYS
from ex_leagues import APPROVED_LEAGUES
from research.performance_v1_approval import SETTINGS
from run_ex_prospective_pipeline import portable_facts

run, cache, prior, out = map(Path,sys.argv[1:])
TRT=ZoneInfo("Europe/Istanbul")
fields=("2.5_UST","KG_VAR","MS1","MS2")
labels={"2.5_UST":"2.5 ÜST","KG_VAR":"KG VAR","MS1":"MS1","MS2":"MS2"}
def load(path):
    return json.loads(path.read_bytes())
def keyed_csv(path):
    return {(r["event"],r["market"]):r for r in csv.DictReader(path.open())}
def utc(s):
    return datetime.fromisoformat(s.replace("Z","+00:00"))
def number(s):
    return float(s) if s not in ("",None) else None
def pct(p):
    return "—" if p is None else f"%{100*p:.2f}".replace(".",",")
def odds(p):
    return "—" if p is None else f"{p:.4f}".rstrip("0").rstrip(".").replace(".",",")
def verify(name):
    pack=load(run/name)
    for key,digest in pack["sha256"].items():
        assert sha256((run/key).read_bytes()).hexdigest()==digest,key
verify("seal.json")
verify("short-form-seal.json")
report=load(run/"report.json")
dfb_replay={r["event"]:r["status"] for r in load(out/"dfb-fixture-replay.json")} if (out/"dfb-fixture-replay.json").is_file() else {}
old=keyed_csv(prior/"live-markets.csv")
previous_report=load(prior/"report.json")
new=keyed_csv(run/"live-markets.csv")
short={r["event_id"]:r for r in load(run/"short-form-challenger.json")["fixtures"]}
move={r["event_id"]:r for r in load(run/"division-transition-research.json")["fixtures"]}
forecasts={r["event_id"]:r for r in report["fixtures"]}
previous_forecasts={r["event_id"]:r for r in previous_report["fixtures"]}
daily={}
model_details={}
board={}
board_counts=Counter()
board_sources=[]
for capture in sorted(run.glob("*/capture.json")):
    cap=load(capture)
    path=capture.parent/"daily-analysis.json"
    if path.exists():
        rows_at=load(path)
        daily.update((r["fixture"]["event_id"],r) for r in rows_at)
        targets=[]
        for r in rows_at:
            f=r["fixture"]
            reference=new.get((f["event_id"],"MS1"),{})
            if reference.get("model")!="PERFORMANCE-V1" or reference.get("original_reused")=="True":
                continue
            targets.append(dict(event_id=f["event_id"],competition=APPROVED_LEAGUES[f["league"]][1],
                                teams=f["team_ids"],kickoff=utc(f["kickoff_at"]),as_of=utc(r["as_of"])))
        if targets:
            facts=portable_facts(capture.parent/"v1-research-inputs.jsonl")
            for t,features in replay(facts,targets):
                grid=forecast(features,SETTINGS)[1]
                assert all(abs(grid[k]-float(new[t["event_id"],m]["research_probability"]))<1e-12 for m,k in KEYS.items())
                model_details[t["event_id"]]=grid
    for league, rep in cap["reports"].items():
        src=rep["board"]
        raw=(cache/"raw"/src["sha256"]).read_bytes()
        assert sha256(raw).hexdigest()==src["sha256"]
        board_counts[league]+=1
        board_sources.append({"utc_date":cap["day"],"league":league,**src})
        for e in json.loads(raw)["events"]:
            kick=utc(e["date"]).astimezone(TRT)
            if kick.date().isoformat() not in report["days"]:
                continue
            c,=e["competitions"]
            sides={x["homeAway"]:x["team"]["displayName"] for x in c["competitors"]}
            key=e["id"]
            val={"event":key,"league":league,"kickoff_trt":kick.isoformat(),"home":sides["home"],"away":sides["away"],
                 "board_state":e["status"]["type"]["name"],"board_source":src}
            assert key not in board or board[key]==val,(key,league)
            board[key]=val
# Include fixtures whose board state disallows a new model record.
assert {k[0] for k in new}<=set(board)
seal=utc(report["sealed_at"])
out.mkdir(exist_ok=True)
rows=[]
coverage=defaultdict(Counter)
changes=[]
for event,f in sorted(board.items(),key=lambda pair:(pair[1]["kickoff_trt"],pair[1]["league"],pair[0])):
    item=daily.get(event) or {}
    prev=old.get((event,"MS1"))
    kick=utc(f["kickoff_trt"])
    stage=f["board_state"]
    if stage=="STATUS_SCHEDULED" and kick<=seal:
        stage="KICKOFF_PASSED_BY_SEAL"
    if prev and prev["kickoff_trt"]!=f["kickoff_trt"]:
        changes.append({"event":event,"prior":prev["kickoff_trt"],"new":f["kickoff_trt"],"reason":"PROVIDER_TIME_CHANGED"})
    first_rows=[]
    diag=item.get("domestic_diagnostics") or {}
    form_gaps={s:{k:v for k,v in h.items() if k in ("reason","sample_counts","missing_samples")} for s,h in diag.items()}
    errors=[e for e in report["errors"] if e.get("event")==event]
    scenarios=model_details.get(event) or ((item.get("performance_v1") or {}).get("EX-V43-PERFORMANCE-V1") or {})
    if scenarios.get("draw") is not None:
        assert abs(sum(scenarios[x] for x in ("home_win","away_win","draw"))-1)<1e-9
    challenger=short.get(event) or {}
    if challenger.get("markets"):
        assert abs(sum(challenger["markets"][k] for k in ("MS1","MS2"))+challenger["draw"]-1)<1e-9
    for m in fields:
        row=new.get((event,m)) or {}
        price=(item.get("market_values") or {}).get(m,{})
        selected=price.get("selected_quote") or {}
        value=number(row.get("research_probability"))
        other=old.get((event,m)) or {}
        before=number(other.get("research_probability"))
        second=(challenger.get("markets") or {}).get(m)
        transition=(move.get(event,{}).get("markets") or {}).get(m)
        reasons=(row.get("issues") or "").split(";")
        first=(reasons[0] if reasons[0] else (errors[0]["error"] if errors else stage if not row else ""))
        if value is None and form_gaps:
            first="; ".join(s+":"+str(g.get("reason") or ",".join(g.get("missing_samples",[]))) for s,g in form_gaps.items()
                            if g.get("reason") or g.get("missing_samples")) or first
        if value is not None and before is not None and abs(value-before)>1e-12:
            a=previous_forecasts.get(event,{}).get("input_fingerprint")
            b=forecasts.get(event,{}).get("input_fingerprint")
            cause=("MODEL_INPUT_FINGERPRINT_CHANGED" if a and b and a!=b else "SOURCE_DELTA_NOT_ISOLATED")
        elif value is not None and before is not None:
            cause="SAME_RECOMPUTED_PROBABILITY"
        else:
            cause="NO_PAIRED_BASELINE"
        o=selected.get("decimal_odds")
        r={**{k:v for k,v in f.items() if k!="board_source"},"status_at_seal":stage,"market":m,
           "official_fixture":(item.get("fixture_evidence") or {}).get("status","UNVERIFIED"),
           "official_dfb_replay":dfb_replay.get(event),"model":row.get("model",""),"prior_probability":before,"main":value,"short":second,"transition":transition,
           "difference_pp":100*(value-before) if value is not None and before is not None else None,"difference_reason":cause,
           "decision_cutoff_utc":item.get("as_of"),"verified_price":o,"price_source":selected.get("source"),"bookmaker":selected.get("bookmaker"),
           "price_observed_at":selected.get("observed_at"),"price_sha256":selected.get("sha256"),
           "reported_price":number(row.get("reported_decimal_odds")),"reported_price_method":row.get("reported_price_method",""),
           "reported_price_quotes":json.dumps(price.get("reported_price_quotes") or [],ensure_ascii=False),
           "break_even":1/o if o else None,"price_window_trt":(kick-timedelta(hours=72)).isoformat(),
           "context_window_trt":(kick-timedelta(hours=48)).isoformat(),"decision":row.get("production_decision","BLOCKED"),
           "production_score":row.get("production_score","BLOCKED"),"first_open":first,
           "issues":row.get("issues",""),"draw_main":scenarios.get("draw"),"draw_short":challenger.get("draw"),
           "scenarios":json.dumps(scenarios.get("score_scenarios") or {}),
           "one_side_three_plus":scenarios.get("one_side_three_plus"),
           "form_gaps":json.dumps(form_gaps,ensure_ascii=False),"price_status":price.get("price_status","UNAVAILABLE")}
        rows.append(r);first_rows.append(r)
    groups=[coverage[(kick.date().isoformat(),f["league"])],coverage[(kick.date().isoformat(),"ALL")]]
    for c in groups:
        c["fixtures"]+=1
        c["official"]+=first_rows[0]["official_fixture"]=="FIXTURE_CROSS_VERIFIED"
        c["official_dfb_replay"]+=dfb_replay.get(event)=="FIXTURE_CROSS_VERIFIED"
        c["main"]+=first_rows[0]["model"]=="PERFORMANCE-V1"
        c["saha5"]+=first_rows[0]["model"]=="Saha-5"
        c["short"]+=all(x["short"] is not None for x in first_rows)
        c["transition"]+=all(x["transition"] is not None for x in first_rows)
        c["missing_main"]+=any(x["main"] is None for x in first_rows)
        c["priced"]+=sum(x["verified_price"] is not None for x in first_rows)
        c["average"]+=sum(x["reported_price_method"]=="BOOKMAKER_MEAN" for x in first_rows)
        c["PASS"]+=sum(x["decision"]=="PASS" for x in first_rows)
        c["BLOCKED"]+=sum(x["decision"]=="BLOCKED" for x in first_rows)
        c["precalibration"]+=sum(x["production_score"]=="ELIGIBLE_PRECALIBRATION" for x in first_rows)
        c["FINAL"]+=sum(x["decision"]=="FINAL" for x in first_rows)
    if event not in forecasts and stage!="STATUS_SCHEDULED":
        for x in first_rows:
            archive=old.get((event,x["market"])) or {}
            x["archived_probability"]=number(archive.get("research_probability"))
for r in rows:r.setdefault("archived_probability",None)
assert len(rows)==4*len(board)
def write_csv(name,seq,cols):
    with (out/name).open("w",newline="") as h:
        writer=csv.DictWriter(h,cols,lineterminator="\n");writer.writeheader();writer.writerows(seq)
market_columns=list(rows[0])
write_csv("mac-pazar.csv",rows,market_columns)
high=[r for r in rows if r["status_at_seal"]=="STATUS_SCHEDULED" and max(r["main"] or 0,r["short"] or 0,r["transition"] or 0)>.70]
def strength(r):
    a,b=r["main"],r["short"]
    both=(a or 0)>.70 and (b or 0)>.70
    return (0 if both else 1,-(min(a,b) if both else max(a or 0,b or 0,r["transition"] or 0)))
high.sort(key=lambda r:(r["kickoff_trt"][:10],*strength(r),r["event"]))
for r in high:
    r["over70_models"]=",".join(k for k in ("main","short","transition") if (r[k] or 0)>.70)
    r["main_and_short_over70"]=(r["main"] or 0)>.70 and (r["short"] or 0)>.70
write_csv("70-ustu.csv",high,[*market_columns, "over70_models", "main_and_short_over70"])
coverage_rows=[{"day":day,"league":league,**v} for (day,league),v in sorted(coverage.items())]
write_csv("kapsam.csv",coverage_rows,list(coverage_rows[0]))
counts={"fixtures":len(board),"market_rows":len(rows),"previous_reported_fixtures":104,"previous_reported_markets":416,
        "board_counts":dict(board_counts),"dfb_exact_identity_replay":sum(x=="FIXTURE_CROSS_VERIFIED" for x in dfb_replay.values()),"published_v1":sum(1 for _ in csv.DictReader((run/"v1-approved-selections.csv").open())),
        "published_final":sum(1 for _ in csv.DictReader((run/"final-selections.csv").open())),
        "high_markets":len(high),"high_matches":len({r["event"] for r in high}),
        "high_both":sum(r["main_and_short_over70"] for r in high),
        "days":{day:dict(c) for (day,l),c in coverage.items() if l=="ALL"},
        "available_previous_overlap":len(set(board)&{e for e,m in old}),
        "available_previous_scope_comparison":changes,"full_104_row_baseline_available":False,
        "errors":report["errors"],"fresh_seal":report["sealed_at"],"run_started_utc":report["cutoff"]}
(out/"summary.json").write_text(json.dumps(counts,ensure_ascii=False,indent=2)+"\n")
(out/"board-sources.json").write_text(json.dumps(board_sources,ensure_ascii=False,indent=2)+"\n")
lines=["# 11–13 Aralık 2026 TRT maç önü analizi","",
       f"Motor af36ade9 · Başlangıç {utc(report['cutoff']).astimezone(TRT).isoformat()} · Mühür {seal.astimezone(TRT).isoformat()}.",
       f"{len(board)} fikstür / {len(rows)} pazar. Önceki bildirilen kapsam 104 / 416. Tam eski olay tablosu bulunmadığı için bütün fikstür farkları denetlenemedi. 11 Aralık'ın mevcut özgün arşivi satır bazında karşılaştırıldı.","",
       "Hücrelerde ana / kısa form / lig geçişi, ardından seçilen gerçek fiyat ve motor kararı yer alır. Tam kaynak, fiyat ortalaması, başa baş, form ve açık koşullar CSV'de.",""]
for day in report["days"]:
    lines += [f"## {day} TRT","","| Saat | Lig | Maç | Durum | Ana model | 2.5 ÜST | KG VAR | MS1 | MS2 |","|---|---|---|---|---|---|---|---|---|"]
    day_rows=[r for r in rows if r["kickoff_trt"][:10]==day]
    for i in range(0,len(day_rows),4):
        group=day_rows[i:i+4];a=group[0]
        show=lambda r:" / ".join(pct(r[k]) for k in ("main","short","transition"))+" · "+odds(r["verified_price"])+" · "+r["decision"]
        lines.append("| "+" | ".join([a["kickoff_trt"][11:16],a["league"],a["home"]+"–"+a["away"],a["status_at_seal"],a["model"] or "Açık",*[show(r) for r in group]])+" |")
    lines += ["","### %70 üstü araştırma","","| Maç | Pazar | Ana | Kısa | Lig geçişi | Fiyat | Ortalama | Başa baş | İlk açık koşul |","|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in high:
        if r["kickoff_trt"][:10]==day:
            lines.append("| "+" | ".join([r["home"]+"–"+r["away"],labels[r["market"]],pct(r["main"]),pct(r["short"]),pct(r["transition"]),odds(r["verified_price"]),odds(r["reported_price"]),pct(r["break_even"]),r["first_open"].replace("|","/")])+" |")
    lines.append("")
lines += ["## Motorun onaylı listeleri","",
          f"V1 onaylı seçim {counts['published_v1']}. Standart EX FINAL {counts['published_final']}.","",
          "[Tam maç-pazar CSV](mac-pazar.csv) · [Gün ve lig kapsamı](kapsam.csv) · [%70 üstü sinyaller](70-ustu.csv) · [Pano kaynakları](board-sources.json)"]
(out/"RAPOR.md").write_text("\n".join(lines)+"\n")
print(json.dumps(counts,ensure_ascii=False))
