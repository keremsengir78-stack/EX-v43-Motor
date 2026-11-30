import csv,hashlib,json,sys
from collections import defaultdict,Counter
from pathlib import Path
from datetime import datetime
from ex_espn_provider import ESPN_LEAGUES
from ex_history_archive import utc
from run_ex_prospective_pipeline import portable_facts
root,out,fact_path=map(Path,sys.argv[1:])
base=root/'records/batch-analysis'
batch=base/'2026-11-27_2026-11-29'
def sealed(p,n):
 b=(p/n).read_bytes()
 assert hashlib.sha256(b).hexdigest()==json.loads((p/'seal.json').read_bytes())['file_sha256'][n]
 return b
quality=json.loads(sealed(batch/'quality-audit-20261130T053859Z','report.json'))
prior=batch/'candidate-coverage-20261130T061458Z'
coverage=list(csv.DictReader(sealed(prior,'match-markets.csv').decode('utf-8-sig').splitlines()))
rows=defaultdict(dict)
for r in coverage:rows[r['event_id']][r['market']]=r
def american(v):
 try:
  x=int(v)
  if abs(x)>=100:return 100/(x+100) if x>0 else -x/(100-x)
 except (TypeError,ValueError):pass
def legs(q):
 ml=q.get('moneyline') or {}; ttl=q.get('total') or {}
 val=lambda grid,s:(grid.get(s) or {}).get('close') or {}
 a={k:american(val(ml,s).get('odds')) for k,s in [('1','home'),('X','draw'),('2','away')]}
 if a['X'] is None:a['X']=american((q.get('drawOdds') or {}).get('moneyLine'))
 for k,l in [('over','o2.5'),('under','u2.5')]:
  v=val(ttl,k);a[k]=american(v.get('odds')) if v.get('line')==l else None
 a.update(yes=None,no=None)
 return a
sets={'2.5_UST':('over','under'),'KG_VAR':('yes','no'),'MS1':('1','X','2'),'MS2':('1','X','2')}
market={k:[] for k in sets}
joint=[]
for day,tag in [('27','2039'),('28','1629'),('29','1831')]:
 p=base/f'2026-11-{day}'/f'daily-refresh-{tag}-trt'
 seal=json.loads((p/'seal.json').read_bytes()); end=utc(seal['sealed_at'])
 sealed(p,'raw-captures.tar.gz')
 raw={f.name:f for f in (out/day).glob('**/raw/*')}
 decoded={}
 dayrows=[x for x in json.loads(sealed(p,'decision-refresh.json'))['fixtures'] if x['fixture']['event_id'] in rows]
 for x in dayrows:
  f=x['fixture']; event=f['event_id']; kick=utc(f['kickoff_at'])
  groups={}
  for v in x['market_values'].values():
   for a in v.get('observed_quotes',[]):
    if a['sha256'] not in raw or not utc(a['observed_at'])<=end<kick:continue
    digest=a['sha256']
    if digest not in decoded:
     b=raw[digest].read_bytes()
     assert hashlib.sha256(b).hexdigest()==digest
     decoded[digest]=json.loads(b)
    data=decoded[digest]
    fixtures=data.get('events',[]) or [data.get('header') or {}]
    es=[z for z in fixtures if str(z.get('id'))==event]
    if len(es)!=1:continue
    c,=es[0]['competitions']
    ts={u['homeAway']:str(u['team']['id']) for u in c['competitors']}
    assert ts==f['team_ids'] and utc(c['date'])==kick
    for q in (c.get('odds') or data.get('odds') or []):
     if (q.get('provider') or {}).get('name')==a['bookmaker']:
      g=(a['source'],a['observed_at'],digest,a['bookmaker'])
      val=legs(q)
      if g in groups:assert groups[g]==val
      groups[g]=val
  if any(all(v is not None for v in a.values()) for a in groups.values()):joint.append(event)
  for k,need in sets.items():
   full=[(g,z) for g,z in groups.items() if all(z[i] is not None for i in need)]
   row=rows[event][k]
   record={'event_id':event,'match':row['match'],'date':row['date'],'ex':float(row['probability']),
           'actual':int(row['actual']),'score':row['score']}
   if full:
    g,z=max(full,key=lambda x:(x[0][1],x[0]))
    value=z['2' if k=='MS2' else need[0]]/sum(z[i] for i in need)
    record.update(p_market=value,source=g,raw_implied={i:z[i] for i in need})
   else:record.update(missing=[i for i in need if not any(z[i] is not None for z in groups.values())],
                      raw_groups=len(groups))
   market[k].append(record)
assert all(len(v)==88 and len({r['event_id'] for r in v})==88 for v in market.values())
summary={}
for k,v in market.items():
 n=sum('p_market' in r for r in v)
 summary[k]={'compared':n,'unmeasurable':88-n,'missing':dict(Counter(i for r in v for i in r.get('missing',[]))),
             'market70_ex_below':[r for r in v if r.get('p_market',0)>=.70>r['ex']]}
facts=portable_facts(fact_path)
forms=[]
for event,v in rows.items():
 if v['MS1']['model']!='STAT_VENUE5':continue
 d=quality['fixture_diagnostics'][event]; f=d['fixture']; kick=utc(f['kickoff_at'])
 cut=utc(d['fixture']['fixture_checked_at']); slug=ESPN_LEAGUES[f['league']]
 from ex_leagues import season_bounds
 ss,ps=season_bounds(f['league'],kick.date())
 for side,team in f['team_ids'].items():
  diag=d['baseline_form_windows_by_side'].get(side,{})
  for window in diag.get('missing') or []:
   if window not in ('venue_last10','previous_season_venue'):continue
   matches=[r for r in facts if r['teams'].get(side)==team and r['score'] is not None and r['finished'] and r['captured_at'] and
     max(r['finished'],r['captured_at'])<cut and r['kickoff'].date()<kick.date()]
   prev=lambda r:ps<=r['kickoff'].date()<ss
   elig=[r for r in matches if r['competition']==slug and (window=='venue_last10' or prev(r))]
   alt=[r for r in matches if prev(r) and r['competition']!=slug and r['competition'] in ESPN_LEAGUES.values()
        and not r['competition'].startswith('uefa.')]
   need=10 if window=='venue_last10' else 1
   category=('archive_has_full_window' if len(elig)>=need else
             'other_league_observed_not_proof_of_absence' if window=='previous_season_venue' and alt else
             'coverage_gap_unresolved')
   forms.append({'event_id':event,'match':f"{f['home']} – {f['away']}",'team':team,'side':side,'league':slug,'prematch_cut':str(cut),
     'window':window,'sealed_count':(diag.get('counts') or {}).get(window),'archive_n':len(elig),'category':category,
     'eligible_ids':[r['event_id'] for r in elig],'other_previous_leagues':sorted({r['competition'] for r in alt})})
out.joinpath('report.json').write_text(json.dumps({'market':summary,'all_four_same_snapshot':joint,'market_matches':market,
    'form_counts':dict(Counter(r['category'] for r in forms)),'form':forms},ensure_ascii=False,indent=2)+'\n')
