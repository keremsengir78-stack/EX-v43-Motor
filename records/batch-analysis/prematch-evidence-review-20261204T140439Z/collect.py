import datetime as dt, hashlib,json,sys
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from ex_history_sources import ESPN
root=Path(sys.argv[1]); rows=json.loads(Path(sys.argv[2]).read_bytes())['fixtures']
rows=[r for r in rows if r['kickoff_trt'][:10] in ('2026-12-05','2026-12-06')]
assert len(rows)==81
def fetch(r):
 e=r['event_id']; u=f"{ESPN}/{r['competition']}/summary?event={e}"
 try:
  with urlopen(u,timeout=10) as f: raw=f.read()
  at=dt.datetime.now(dt.timezone.utc).isoformat()
  sha=hashlib.sha256(raw).hexdigest()
  p=root/'raw'/f'{sha}.json'
  if not p.exists():p.write_bytes(raw)
  return e,dict(url=u,sha256=sha,retrieved_at=at)
 except OSError as exc:return e,dict(url=u,error=str(exc))
with ThreadPoolExecutor(max_workers=9) as pool: out=dict(pool.map(fetch,rows))
(root/'sources.json').write_text(json.dumps(out,indent=2)+'\n')
print(len(out),sum('error' in x for x in out.values()))
