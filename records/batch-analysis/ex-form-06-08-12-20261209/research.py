from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from lxml import html
import hashlib, json, re, sys
from ex_cross_verify import norm
from ex_official_calendar import dfb_second_division_fixtures
from ex_engine import weighted_form, distribution, form_sample_rows
from ex_history_archive import utc
d=Path(sys.argv[1]);cut=date(2026,12,9); first=date(2026,7,1); prior=date(2025,7,1)
def parse(name): return html.fromstring((d/(name+".raw")).read_bytes())
def clean(node): return ' '.join(node.text_content().split())
def row(lg,day,home,away,score,event):
 return dict(league=lg,date=day,home=home,away=away,hg=score[0],ag=score[1],event_id=event)
def slovan(name,year):
 for tr in parse(name).xpath('//tr[contains(@class,"zapasy ")]'):
  t=tr.xpath('./td')
  if len(t)<8:continue
  code=tr.xpath('.//a[contains(@href,"league=NL-") and contains(@class,"zapas_link")]/@href')
  logos=[t[i].xpath('.//img/@class') for i in (4,6)]
  if len(code)!=1 or any(len(x)!=1 for x in logos):continue
  final=re.fullmatch(r'(\d+)\s*:\s*(\d+)',clean(t[5]))
  short=t[0].xpath('.//span[contains(@class,"visible-xs")]')
  if not final or not short:continue
  day,month=map(int,clean(short[0]).strip('.').split('.'))
  dt=date(year+(month<7),month,day)
  home,away=(x[0].split()[-1] for x in logos)
  if "SLOV" in (home,away) and dt < cut:
   yield row("sk.1",dt,home,away,tuple(map(int,final.groups())),code[0].split("gameID=")[1])
def shakhtar(name):
 for tr in parse(name).xpath('//tr[contains(concat(" ",@class," ")," fixture ")]'):
  t=tr.xpath('./td')
  if len(t)!=5 or clean(t[3])!="Ukrainian Premier League": continue
  marker=t[0].xpath(".//span/@class")
  side="A" if any("fixture-type_away" in c.split() for c in marker) else "H" if any("fixture-type_home" in c.split() for c in marker) else None
  dt,opponent=datetime.strptime(clean(t[1]),"%a %d %b %y").date(),clean(t[2])
  score=re.fullmatch(r'(\d+)\s*-\s*(\d+)',clean(t[4]))
  if not score or side not in {"H","A"} or dt>=cut:continue
  home,away=("Shakhtar",opponent) if side=="H" else (opponent,"Shakhtar")
  url=tr.xpath('ancestor::table[1]/preceding-sibling::a[1]/@href | ancestor::a[1]/@href')[0]
  yield row("ua.1",dt,home,away,tuple(map(int,score.groups())),url)
left=[*slovan("slovan-matches",2026),*slovan("slovan25",2025)]
right=[*shakhtar("shakhtar26"),*shakhtar("shakhtar25")]
def unique(rows):
 result={}
 for r in rows:
  if result.setdefault(r["event_id"],r)!=r: raise ValueError("Conflicting club event")
 return list(result.values())
left,right=unique(left),unique(right)
a,ha=weighted_form(left,"SLOV","home",cut,"sk.1",first,prior)
b,hb=weighted_form(right,"Shakhtar","away",cut,"ua.1",first,prior)
print("club windows", len(left),ha["counts"],len(right),hb["counts"])
probabilities=None
if a and b and ha["counts"][:2]==hb["counts"][:2]==[5,10]:
 p=distribution((a[0]+b[1])/2,(b[0]+a[1])/2)
 probabilities={k:p[k] for k in ("over25","btts","home_win","draw","away_win")}
print(probabilities)
verified=[]
rounds=set((d/"rounds").read_text().split())
for n in rounds:
 raw=(d/f"dfb3-{n}.raw").read_text()
 for chunk in re.split(r'(?=<div\s+class="c-MatchTable-row"\s*>)',raw):
  data=list(dfb_second_division_fixtures(chunk))
  if len(data)!=1 or data[0][4][1]!="energie-cottbus":continue
  event,day,clock,teams,slugs,_,_=data[0]
  score=re.findall(r'<div class="c-MatchTable-score">\s*<a\b[^>]*>\s*(\d{1,2})\s*:\s*(\d{1,2})\s*</a>',chunk)
  if len(score)!=1:continue
  kickoff=datetime.strptime(day+" "+clock,"%d.%m.%Y %H:%M").replace(tzinfo=ZoneInfo("Europe/Berlin")).astimezone(timezone.utc)
  for item in json.loads((d/"bl3.raw").read_bytes()):
   if (not item["matchIsFinished"] or item["group"]["groupOrderID"]!=int(n)
       or utc(item["matchDateTimeUTC"])!=kickoff or "cottbus" not in norm(item["team2"]["teamName"])
       or norm(teams[0])!=norm(item["team1"]["teamName"])):continue
   regulation=[(r["pointsTeam1"],r["pointsTeam2"]) for r in item["matchResults"] if r["resultTypeKind"]=="After90Minutes"]
   if regulation==[tuple(map(int,score[0]))]:
    verified.append({"dfb_event":event,"provider_event":item["matchID"],"kickoff":kickoff.isoformat(),"score":regulation[0],"teams":teams,"round":n})
print("Cottbus",len(verified),verified)
out={"status":"RESEARCH_ONLY","captured_report_at":datetime.now(timezone.utc).isoformat(),
     "ucl":{"match":"Slovan Bratislava–Shakhtar Donetsk","probabilities":probabilities,"form":{"home":ha,"away":hb},
            "home_history":left,"away_history":right},
     "cottbus":{"cross_verified_previous_3_liga_away":verified,"production_eligible":False}}
(d/"research.json").write_text(json.dumps(out,default=str,ensure_ascii=False,indent=2)+"\n")
