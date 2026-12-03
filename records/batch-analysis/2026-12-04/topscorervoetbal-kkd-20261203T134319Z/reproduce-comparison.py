import json,re,hashlib,sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict,Counter
from zoneinfo import ZoneInfo
p=Path('/tmp/ex-topscore')
ids=set((p/'ids').read_text().split())
espn=defaultdict(dict)
for f in (p/'files').read_text().splitlines():
 try:
  raw=Path(f).read_bytes(); d=json.loads(raw)
  dig=hashlib.sha256(raw).hexdigest()
  es=d.get('events',[]) if isinstance(d,dict) else []
  if isinstance(d,dict) and isinstance(d.get('header'),dict):es=[d['header']]
  for e in es:
   if not isinstance(e,dict) or e.get('id') not in ids:continue
   c,=e['competitions']
   if not (c.get('status') or e.get('status') or {}).get('type',{}).get('completed'):continue
   t={x['homeAway']:x for x in c['competitors']}
   date=datetime.fromisoformat(c['date'].replace('Z','+00:00')).astimezone(ZoneInfo('Europe/Amsterdam')).date().isoformat()
   row=tuple((t[s]['team']['id'],t[s]['team']['displayName'],int(t[s]['score'])) for s in ('home','away'))
   espn[e['id']].setdefault((date,row),set()).add(dig)
 except (ValueError,KeyError,TypeError,AttributeError):continue
print('ESPN',len(espn),Counter(map(len,espn.values())))
print('teamnames',sorted({(id,n) for options in espn.values() for _,teams in options for id,n,_ in teams}))
months='januari februari maart april mei juni juli augustus september oktober november december'.split()
site=defaultdict(list)
for year in (2025,2026):
 lines=json.loads((p/f'{year}.json').read_bytes())
 count=0
 for k,v in lines.items():
  m=re.fullmatch(r'(.+?) - (.+?) (\d+) - (\d+)',v.strip())
  if not m or int(k)<220:continue
  when=next((lines[str(int(k)+j)].strip() for j in range(1,4) if lines.get(str(int(k)+j),'').strip()),'')
  date=re.fullmatch(r'(\d+) (\w+) (\d{4})',when)
  if not date:continue
  day,month,y=date.groups()
  if month not in months:continue
  day=f'{y}-{months.index(month)+1:02}-{int(day):02}'
  h,a,hg,ag=m.groups()
  site[day,h,a].append((int(hg),int(ag),year,int(k)));count+=1
 print('site',year,count)
print('site names',sorted({n for _,h,a in site for n in (h,a)}))
alias={'Roda JC Kerkrade':'Roda','MVV Maastricht':'Maastricht','FC Dordrecht':'Dordrecht','FC Den Bosch':'Den Bosch','FC Volendam':'Volendam','AZ Alkmaar II':'Jong AZ','VVV Venlo':'VVV-Venlo','ADO Den Haag':'Den Haag','SC Cambuur':'Cambuur'}
rows=[]
for event in sorted(ids):
 opts=espn[event]
 if len(opts)!=1:
  rows.append(dict(event=event,status='espn_missing' if not opts else 'espn_ambiguous'));continue
 (date,t),hashes=next(iter(opts.items()))
 home,away=[alias.get(n,n) for _,n,_ in t]; opts2=site[date,home,away]; score=tuple(s for _,_,s in t)
 values={tuple(x[:2]) for x in opts2}
 status='missing' if not values else 'site_ambiguous' if len(values)>1 else 'exact' if score in values else 'conflict'
 rows.append(dict(event=event,date=date,teams=t,espn_sha256=sorted(hashes),site=opts2,status=status))
print(Counter(r['status'] for r in rows))
print([r for r in rows if r['status'] not in ('exact','espn_missing')][:30])
(p/'comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
