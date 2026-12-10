from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,UTC
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys

out=Path(sys.argv[1]); out.mkdir(exist_ok=True)
urls={
 "uel-official-api":"https://match.uefa.com/v5/matches?competitionId=3&seasonYear=2027&fromDate=2026-12-10&toDate=2026-12-10&limit=50",
 "uecl-official-api":"https://match.uefa.com/v5/matches?competitionId=2067&seasonYear=2027&fromDate=2026-12-10&toDate=2026-12-10&limit=50",
 "uecl-season-matches":"https://www.uefa.com/uefaconferenceleague/history/seasons/2027/matches/",
 "uel-season-matches":"https://www.uefa.com/uefaeuropaleague/history/seasons/2027/matches/",
 "czech-federation":"https://www.fotbal.cz/souteze/",
 "cyprus-omonia-club":"https://www.omonoiafc.com.cy/",
 "cyprus-pafos-club":"https://pafosfc.com.cy/",
 "croatia-federation":"https://semafor.hns.family/en/competitions/",
 "slovenia-federation":"https://www.nzs.si/tekmovanja/?id_menu=237",
 "lithuania-league":"https://alyga.lt/turnyrine-lentele/1",
 "norway-lillestrom-club":"https://www.lsk.no/terminliste",
 "georgia-league":"https://erovnuliliga.ge/en/schedule",
 "kazakhstan-league":"https://qfl.kz/en/matches/",
 "serbia-league":"https://www.superliga.rs/",
 "bulgaria-league":"https://efbetliga.bg/",
 "hungary-federation":"https://adatbank.mlsz.hu/",
 "armenia-federation":"https://www.ffa.am/en",
 "israel-league":"https://www.football.co.il/",
 "andorra-federation":"https://www.faf.ad/",
 "latvia-league":"https://tonybetvirsliga.lv/",
 "gibraltar-federation":"https://www.gibraltarfa.com/",
 "albania-federation":"https://fshf.org/",
 "bosnia-federation":"https://www.nfsbih.ba/",
}
def fetch(item):
 name,url=item; p=out/(name+".raw")
 r=subprocess.run(["curl","--compressed","-LsS","--max-time","10","--max-filesize","5000000","-o",str(p),"-w","%{http_code} %{url_effective}",url],capture_output=True,text=True)
 data=p.read_bytes() if p.exists() else b""
 return name,{"url":url,"http_and_effective_url":r.stdout,"observed_at":datetime.now(UTC).isoformat(),"sha256":sha256(data).hexdigest() if data else None,"bytes":len(data),"error":r.stderr.strip()}
with ThreadPoolExecutor(max_workers=6) as pool:
 result=dict(pool.map(fetch,urls.items()))
(out/"manifest.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
for k,v in result.items(): print(k,v["http_and_effective_url"],v["bytes"])
