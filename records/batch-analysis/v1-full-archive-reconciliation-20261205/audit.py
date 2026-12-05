import collections
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil

from ex_calibrator_registry import MODEL_VERSION, probability
from ex_evidence_store import artifact_base_name
from ex_history_archive import utc
from ex_performance_v1 import CANDIDATE, KEYS
from ex_production_calibration_samples import settled_production_samples, production_score_status
from research.performance_v1_approval import SETTINGS, sealed_predictions, paired_outcomes, calibrate_market, APPROVED
from run_ex_prospective_pipeline import archive_history, select_evaluation_rows

base=Path('/tmp/ex-full-archive')
store=Path('/tmp/tmp.JQeGnzdYGz')
repo=Path.cwd()
cut=datetime.now(timezone.utc)
pkgs={}
bad=[]
def digest(raw):return hashlib.sha256(raw).hexdigest()
for name,category in [('pred','prematch-and-research'),('result','settlement-and-performance'),('freeze','frozen-candidates')]:
 dest=base/name
 pkgs[name]=[]
 for index in sorted((store/'records'/category).glob('*.json')):
    rec=json.loads(index.read_bytes())
    target=dest/index.stem
    selected={k:v for k,v in rec['files'].items() if (
       name=='freeze' or
       name=='pred' and PurePosixPath(k).name in ('daily-analysis.json','forecasts.jsonl') or
       name=='result' and (k.startswith('settlement-cache/raw/') or PurePosixPath(k).name in ('outcomes.jsonl','tracked-verified-outcomes.jsonl')))}
    try:
       if not selected: raise ValueError('no applicable files')
       assert str(rec['receipt']['id'])==index.stem
       target.mkdir(parents=True,exist_ok=True)
       for path,h in selected.items():
          parts=PurePosixPath(path)
          assert not parts.is_absolute() and '..' not in parts.parts
          raw=(store/'objects'/h[:2]/h).read_bytes()
          assert digest(raw)==h
          file=target/path
          file.parent.mkdir(parents=True,exist_ok=True)
          file.write_bytes(raw)
       (target/'receipt.json').write_text(json.dumps(rec['receipt']))
       pkgs[name].append(index.stem)
    except (OSError,ValueError,AssertionError) as e:
       bad.append(dict(kind=name, id=index.stem, error=str(e)))
       shutil.rmtree(target,ignore_errors=True)
for folder in (repo/'evidence/v1-settlement-2026-12-05').glob('v1-*'):
 shutil.copytree(folder,base/'result'/folder.name,dirs_exist_ok=True)
 pkgs['result'].append(folder.name)

known={x for v in pkgs.values() for x in v}
local={}
for receipt in Path('/tmp').glob('**/receipt.json'):
 try:
    meta=json.loads(receipt.read_bytes()); asset=str(meta.get('id',''))
    if asset and asset not in known and artifact_base_name(meta.get('name')) in (
            'ex-prospective-settlement','ex-prospective-forecasts'):
       local.setdefault(asset, []).append(str(receipt.parent))
 except (OSError,ValueError,TypeError):pass
official={}
conflicts=set()
archive_history(base/'result',[],cut,verified_outcomes=official,conflicts=conflicts)
v1=sealed_predictions(
 store/'records/batch-analysis/performance-v1-forward-20261204T134810Z',
 [store/'records/batch-analysis/performance-v1-form-delta-20261204T135409Z',
  store/'records/batch-analysis/v1-daily-application-20261205/live',
  store/'records/batch-analysis/v1-daily-rollout-20261205'],cut)
base_v1=len(v1)
legacy={}
reject=collections.Counter()
legacy_reject=collections.Counter()
all_daily=set()
production_seen=collections.Counter()
weighted=collections.Counter()
old_forecasts={}
frozen_reject=collections.Counter()
def prefer(records,key,value):
 old=records.get(key)
 if old and (old['competition'],old['teams'],utc(old['kickoff_at']))!=(value['competition'],value['teams'],utc(value['kickoff_at'])):
    reject['fixture_identity_conflict']+=1
    return
 if not old or utc(value['sealed_at'])<utc(old['sealed_at']): records[key]=value
 else:reject['duplicate_market_record']+=1
for f in (base/'pred').glob('*/receipt.json'):
 seal=utc(json.loads(f.read_bytes())['created_at'])
 for path in f.parent.rglob('daily-analysis.json'):
    for row in json.loads(path.read_bytes()):
       fixture=row['fixture']
       e=fixture['event_id']
       all_daily.add(e)
       kickoff=utc(fixture['kickoff_at'])
       if not utc(row['as_of'])<=seal<kickoff:
          legacy_reject['late_or_invalid_daily_seal']+=1
          continue
       if row.get('production_score_model_version')==MODEL_VERSION:
          for m in KEYS:
             key=e,m
             s=row['markets']['markets'].get(m,{})
             g=row['auto_control_by_market'].get(m,{})
             production_seen[key]+=1
             if production_score_status(s,g)['status']=='ELIGIBLE_PRECALIBRATION': weighted[key]+=1
       v=row.get('performance_v1') or {}
       if CANDIDATE not in v:
          legacy_reject['no_v1_prediction']+=1
          continue
       if tuple(v.get('settings') or ())!=SETTINGS:
          legacy_reject['different_settings']+=1
          continue
       for m,k in KEYS.items():
          p=v[CANDIDATE].get(k)
          if not probability(p):
             reject['missing_probability']+=1
             continue
          ref=(v.get('league_reference') or {}).get(m)
          item=dict(fixture_id=e,market=m,competition=fixture['league'],teams=fixture['team_ids'],
                    kickoff_at=kickoff.isoformat(),sealed_at=seal.isoformat(),
                    weighted_score=p,reference_probability=ref)
          prefer(legacy,(e,m),item)
 for path in f.parent.rglob('forecasts.jsonl'):
    for line in path.read_text().splitlines():
       row=json.loads(line)
       if row.get('kind')!='PROSPECTIVE_VENUE5_RESEARCH' or not utc(row['forecast_at'])<=seal<utc(row['kickoff']):
          frozen_reject['invalid_or_late_venue5']+=1
          continue
       e=row['event_id']; row['sealed_at']=seal.isoformat()
       if e in old_forecasts:
          old=old_forecasts[e]
          if (row['league'],row['teams'],utc(row['kickoff']))!=(old['league'],old['teams'],utc(old['kickoff'])):
             frozen_reject['venue5_identity_conflict']+=1
             continue
          frozen_reject['duplicate_venue5']+=1
       if e not in old_forecasts or seal<utc(old_forecasts[e]['sealed_at']):old_forecasts[e]=row

# Preserve the earliest matched prediction that actually carries the same-cut league reference.
# Legacy Poisson baselines do not supply a frozen league frequency for V1.
combined=dict(v1)
for key,item in legacy.items():
 if key not in combined or probability(item['reference_probability']):
    prefer(combined,key,item)
rows=paired_outcomes(combined,official,cut)
bound_rows=paired_outcomes(v1,official,cut)
joined_venue=[]
for event, p in old_forecasts.items():
 proof=official.get(event)
 if not proof:
    frozen_reject['venue5_no_verified_result']+=1
    continue
 result=proof[1]
 if (p['teams'],p['league'],utc(p['kickoff']))!=(result['teams'],result['league'],utc(result['kickoff'])):
    frozen_reject['venue5_result_identity_mismatch']+=1
    continue
 if not utc(p['kickoff'])<utc(result['finished'])<=utc(result['settled_at'])<=proof[0]:
    frozen_reject['venue5_result_time_mismatch']+=1
    continue
 joined_venue.append({**p,'labels':result['labels'],'finished':result['finished']})
frozen=[]
for p in (base/'freeze').glob('*/frozen-candidates.json'):
 d=json.loads(p.read_bytes())
 eligible=select_evaluation_rows(d,joined_venue)
 frozen.append(dict(id=p.parent.name, matched=len(joined_venue), outside_training=len(eligible),
                    fitted_markets=list(d['coefficients']), by_market={m:sum(
                      probability(r.get('short',{}).get(m)) for r in eligible) for m in d['coefficients']},
                    not_eligible=len(joined_venue)-len(eligible)))
samples=settled_production_samples(base/'pred',[x[1] for x in official.values()],cut)
net={}
for m in KEYS:
 archived=[p for (_,k),p in combined.items() if k==m]
 matched=[p for p in rows if p['market']==m]
 base_matched=[p for p in bound_rows if p['market']==m and probability(p['reference_probability'])]
 net[m]=dict(v1_unique_before=sum(k==m for _,k in v1),v1_unique_after=len(archived),
             verified_before=1,verified_after=len(matched),
             without_verified_result=len(archived)-len(matched),
             sealed_without_same_cut_league_reference=sum(not probability(p["reference_probability"]) for p in archived),
             verified_without_same_cut_league_reference=sum(not probability(p['reference_probability']) for p in matched),
             paired_training_before=1,paired_training_after=sum(probability(p['reference_probability']) for p in matched),
             base_batch_current_paired=len(base_matched),
             approval=calibrate_market(matched,m,APPROVED.get(m),cut)[0],
             standard_unique_markets_seen=sum(k==m for _,k in production_seen),
             standard_eligible_weighted=sum(k==m for _,k in weighted),
             standard_verified_samples=sum(p['market']==m for p in samples))
extra_frozen={}
for label, patterns in {
    'btts_frozen': ('btts-independent-*/forward-predictions.json','btts-followup-*/new-predictions.json','btts-forward-*/new-predictions.json'),
    'favorite_frozen': ('favorite-forward-*/favorite-predictions.json',),
}.items():
    pool={}
    count=collections.Counter()
    for pattern in patterns:
        for path in (store/'records/batch-analysis').glob('**/'+pattern):
            seal=json.loads((path.parent/'seal.json').read_bytes())
            raw=path.read_bytes()
            assert digest(raw)==seal['file_sha256'][path.name]
            bound=utc(seal['sealed_at'])
            for row in json.loads(raw):
                event=row['event_id']
                stamp=utc(row.get('forecast_at') or row['as_of'])
                kickoff=utc(row['kickoff'])
                if not stamp<=bound<kickoff<cut and not stamp<=bound<kickoff:
                    count['late_or_invalid']+=1
                    continue
                identity=(row.get('competition') or row['league'],row.get('teams') or row['team_ids'],kickoff)
                old=pool.setdefault(event,identity)
                if old!=identity:
                    count['conflicting_identity']+=1
    hits=[]
    for event,(league,teams,kickoff) in pool.items():
        item=official.get(event)
        if not item:
            continue
        result=item[1]
        if (result['league'],result['teams'],utc(result['kickoff']))==(league,teams,kickoff):
            hits.append(event)
    extra_frozen[label]=dict(sealed_prospective_fixtures=len(pool), result_matches=sorted(hits),
                            counts=dict(count), status='RESEARCH_COHORT_ONLY')
metadata=[l.split('\t') for l in (base/'github-artifacts.tsv').read_text().splitlines()]
missing=[dict(id=i,name=n,expired=e) for i,n,e in metadata if i not in known and i not in local]
result=dict(cutoff=cut.isoformat(), packages=pkgs, standalone_sealed_forecast_packages=4,
            package_identity_conflicts=sorted(conflicts), unreadable_archive_packages=bad,
            github_only_missing=missing, local_only=local, unique_daily_fixtures=len(all_daily),
            unique_verified_result_fixtures=len(official), dedup=reject, legacy_row_exclusions=legacy_reject,
            frozen_venue5=frozen,frozen_exclusions=frozen_reject, markets=net)
(base/'report.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('packages','markets','github_only_missing')},indent=2)[:6500])
print(json.dumps(net,indent=2))
