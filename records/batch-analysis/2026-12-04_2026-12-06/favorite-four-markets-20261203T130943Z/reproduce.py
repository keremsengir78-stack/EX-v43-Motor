import hashlib,json,sys
from pathlib import Path
from datetime import datetime as D,timezone
from zoneinfo import ZoneInfo
from collections import Counter
from research.favorite_strength import score,probabilities
a=Path(sys.argv[1]); base=a/'records/batch-analysis/2026-12-04_2026-12-06'; src=base/'favorite-forward-20261203T130715Z'; frozen=base/'favorite-strength-20261130T065923Z'
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,r):p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
for s in (src,frozen):
 for f,h in load(s/'seal.json')['file_sha256'].items():assert sha(s/f)==h
assert sha(Path('research/favorite_strength.py'))==sha(frozen/'favorite_strength.py')
trt=ZoneInfo('Europe/Istanbul')
keys=('over25','btts','home_win','draw','away_win')
rows=[]; ids=set()
for r in load(src/'favorite-predictions.json'):
 assert r['event_id'] not in ids
 ids.add(r['event_id']); ref,cand=[score(r['features'],c) for c in (0,.35)]
 assert probabilities(ref)==r['reference'] and probabilities(cand)==r['candidate']
 tot=lambda g:g['lambda_home']+g['lambda_away']
 assert abs(tot(ref)-tot(cand))<1e-12 and abs(ref['over25']-cand['over25'])<1e-12
 rows.append({**r,'reference':ref,'candidate':cand,'deltas':{k:cand[k]-ref[k] for k in keys}})
excluded=load(src/'excluded.json')
assert len(rows)+len(excluded)==len(ids|{r['event_id'] for r in excluded})
now=D.now(timezone.utc)
assert all(D.fromisoformat(r['forecast_at'])<=D.fromisoformat(load(src/'seal.json')['sealed_at'])<=now<D.fromisoformat(r['kickoff']) for r in rows)
out=base/now.strftime('favorite-four-markets-%Y%m%dT%H%M%SZ');out.mkdir()
write(out/'predictions.json',rows)
write(out/'excluded.json',excluded)
stats={}
for day in ('2026-12-04','2026-12-05','2026-12-06'):
 entries=[(r['kickoff'],r['fixture'],r) for r in rows]+[(r['fixture']['kickoff_at'],r['fixture']['home']+' – '+r['fixture']['away'],None) for r in excluded]
 lines=['| TRT | Maç | 2.5 ÜST | KG VAR | MS1 | X | MS2 |','|---|---|---:|---:|---:|---:|---:|']
 count=Counter()
 for t,name,r in sorted(entries):
  t=D.fromisoformat(t).astimezone(trt)
  if t.date().isoformat()!=day:continue
  count['computed' if r else 'missing_full_form']+=1
  vals=[f"{r['reference'][k]:.2%} → {r['candidate'][k]:.2%}" if r else '—' for k in keys]
  lines.append('| '+' | '.join([t.strftime('%H:%M'),name,*vals])+' |')
 (out/(day+'.md')).write_text('\n'.join(lines)+'\n')
 stats[day]=dict(count)
write(out/'report.json',{'daily':stats,'verified_scores':0,'max_delta_over25':max(abs(r['deltas']['over25']) for r in rows),'max_sum_error':max(abs(sum(g[k] for k in keys[2:])-1) for r in rows for g in (r['reference'],r['candidate'])),'btts_delta_range':[min(r['deltas']['btts'] for r in rows),max(r['deltas']['btts'] for r in rows)],'source_seal_sha256':sha(src/'seal.json'),'frozen_seal_sha256':sha(frozen/'seal.json'),'coefficient':.35})
(out/'reproduce.py').write_bytes(Path(__file__).read_bytes())
write(out/'seal.json',{'kind':'PREMATCH_DERIVATION_SAME_COHORT_NO_NEW_SAMPLES','sealed_at':now.isoformat(),'sealed_at_trt':now.astimezone(trt).isoformat(),'file_sha256':{p.name:sha(p) for p in out.iterdir()}})
print(out)
