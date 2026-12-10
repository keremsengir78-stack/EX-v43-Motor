from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,UTC
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys

base, out = map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
tasks={
    "omonia-results":"https://www.omonoiafc.com.cy/omada/",
    "pafos-results":"https://pafosfc.com.cy/category/first-division/",
    "cyprus-club-match-report":"https://pafosfc.com.cy/omonia-nicosia-vs-pafos-fc-f-t-0-0-03-12-2026/",
    "borac-official-team":"https://www.nfsbih.ba/stats/team/54152223/424-fk-borac/",
    "israel-league-team":"https://www.football.co.il/hapoel-beer-sheva",
    "kazakhstan-league-schedule":"https://qfl.kz/en/league/premier-league/schedule/",
    "georgia-league-results":"https://erovnuliliga.ge/en/results",
    "latvia-riga-results":"https://tonybetvirsliga.lv/team/riga-fc/",
    "lithuania-kauno-results":"https://toplyga.lt/komanda/k-zalgiris",
    "albania-egnatia-briefing":"https://fshf.org/sq/uefa-conference-league-egnatia-kerkon-nje-tjeter-mbremje-historike-ne-europe-neser-perballet-me-kauno-zalgiris-ne-air-albania/",
    "serbia-red-star-results":"https://www.superliga.rs/tim/crvena-zvezda/",
    "norway-lillestrom-results":"https://www.lsk.no/resultater",
}
def fetch(item):
    name,url=item; p=out/(name+".raw")
    r=subprocess.run(["curl","--compressed","-LsS","--max-time","12","--max-filesize","5000000","-o",str(p),"-w","%{http_code} %{url_effective}",url],capture_output=True,text=True)
    raw=p.read_bytes() if p.exists() else b""
    return {"name":name,"url":url,"file":p.name,"http_and_effective_url":r.stdout,"observed":datetime.now(UTC).isoformat(),"sha256":sha256(raw).hexdigest() if raw else None,"bytes":len(raw),"error":r.stderr.strip()}
with ThreadPoolExecutor(max_workers=6) as pool:
    docs=list(pool.map(fetch,tasks.items()))
(out/"official-manifest.json").write_text(json.dumps(docs,ensure_ascii=False,indent=2)+"\n")
records=json.loads((base/"2026-12-10/daily-analysis.json").read_bytes())
known={"401915487","401915498","401915486","401915799","401915488","401915489","401915628","401915798"}
from urllib.parse import urlencode
teams=set()
for row in records:
    f=row["fixture"]
    if f["event_id"] in known:
        teams.update(f["team_ids"].values())
archived=Path("records/batch-analysis/ex-dec10-form-recovery-20261209/all-manifest.json")
seen={(r["club"],r["year"]) for r in json.loads(archived.read_bytes())}
targets={(club,year) for club in teams for year in (2025,2026) if (club,year) not in seen}
queries={f"{club}-{season}":f"https://site.api.espn.com/apis/site/v2/sports/soccer/all/teams/{club}/schedule?season={season}"
         for club,season in sorted(targets)}
with ThreadPoolExecutor(max_workers=6) as pool:
    packs=list(pool.map(fetch,queries.items()))
for meta in packs:
    club,year=meta["name"].split("-")
    meta.update(club=club,year=int(year))
    if not meta["http_and_effective_url"].startswith("200 "):
        meta["sha256"]=None
(out/"manifest.json").write_text(json.dumps(packs,ensure_ascii=False,indent=2)+"\n")
print("Official documents",[(m["name"],m["http_and_effective_url"][:3]) for m in docs])
print("ESPN schedules",len(packs),"usable",sum(bool(m["sha256"]) for m in packs))
