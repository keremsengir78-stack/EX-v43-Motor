import json, subprocess, math, hashlib, sys
from pathlib import Path
from collections import Counter
from datetime import timedelta, datetime, timezone
from statistics import mean
from ex_production_calibration_samples import production_score_status
from ex_performance_v1 import replay, forecast, score_model, KEYS
from ex_historical_features import market_labels
from ex_model_challengers import date_partitions
from run_ex_prospective_pipeline import portable_facts

def git(*args):
    return subprocess.check_output(['git',*args])
objects={}
samples=set()
for ref in git('for-each-ref','--format=%(refname)','refs/remotes/origin').decode().splitlines():
    if ref.endswith('/HEAD'): continue
    for line in git('ls-tree','-r',ref).decode().splitlines():
        spec,path=line.split('\t',1)
        oid=spec.split()[2]
        if path.endswith('/daily-analysis.json'):
            objects.setdefault(oid,path)
        if path.endswith('/production-calibration-samples.jsonl'):
            samples.add(oid)
data={hashlib.sha256(blob).hexdigest():blob for oid in objects if (blob:=git('cat-file','blob',oid))}
git_count=len(data)
for path in Path('..').rglob('daily-analysis.json'):
    if 'ex-history-audit-code' not in path.parts:
        blob=path.read_bytes()
        data.setdefault(hashlib.sha256(blob).hexdigest(),blob)
counts=Counter()
fixtures=set()
gates=Counter()
for blob in data.values():
    for row in json.loads(blob):
        f=row.get('fixture',{})
        if f.get('league')!='de.2': continue
        fixtures.add(f['event_id'])
        counts['fixture_snapshots']+=1
        for m in KEYS:
            market=row.get('markets',{}).get('markets',{}).get(m,{})
            gate=row.get('auto_control_by_market',{}).get(m,{})
            p=production_score_status(market,gate)
            if p['status']=='ELIGIBLE_PRECALIBRATION': counts[m]+=1
            gates.update(gate.get('issues',[]))
sample_rows=[json.loads(l) for oid in samples for l in git('cat-file','blob',oid).splitlines() if l.strip()]
facts=[f for f in portable_facts(Path('../ex-daily-dec07/2026-12-07/v1-research-inputs.jsonl')) if f['competition']=='ger.2' and f['score'] is not None and f['finished']]
targets=[{k:f[k] for k in ('event_id','competition','teams','kickoff')} for f in facts]
features={mode:{t['event_id']:x for t,x in replay([{**f,'finished': available(f)} for f in facts],targets)} for mode,available in (
    ('known_capture',lambda f:max(f['finished'],f['captured_at'])),
    ('final_score_kickoff_plus_7d_proxy',lambda f:f['kickoff']+timedelta(days=7)))}
research={}
for mode, lookup in features.items():
    availability = (lambda f:max(f["finished"],f["captured_at"])) if mode=="known_capture" else (lambda f:f["kickoff"]+timedelta(days=7))
    cohort=sorted((f['kickoff'].date(),f['event_id'],f) for f in facts if f['event_id'] in lookup)
    if len({r[0] for r in cohort})<5:
        research[mode]={'eligible':len(cohort),'status':'INSUFFICIENT_TEMPORAL_COVERAGE'}
        continue
    train,val,test=date_partitions(cohort)
    if not all((train,val,test)):
        research[mode]={'eligible':len(cohort),'status':'INSUFFICIENT_CHRONOLOGICAL_SPLIT'}
        continue
    train=[r for r in train if availability(r[2])<val[0][2]['kickoff']]
    val=[r for r in val if availability(r[2])<test[0][2]['kickoff']]
    if len(train)<30 or not val:
        research[mode]={'eligible':len(cohort),'splits':[len(train),len(val),len(test)],'status':'INSUFFICIENT_EARLY_EXAMPLES'}
        continue
    results={}
    def metrics(ps,ys):
        q=[max(1e-12,min(1-1e-12,p)) for p in ps]
        bins=[[i for i,p in enumerate(ps) if min(9,int(p*10))==b] for b in range(10)]
        return {'brier':mean((p-y)**2 for p,y in zip(ps,ys)),'log_loss':-mean(math.log(p if y else 1-p) for p,y in zip(q,ys)),
            'ece':sum(abs(sum(ps[i]-ys[i] for i in ix)) for ix in bins)/len(ys)}
    pred=[forecast(lookup[e],(0,.5,0,1))[1] for _,e,_ in test]
    for m,k in KEYS.items():
        base=mean(market_labels(*r['score'])[m] for _,_,r in train)
        ys=[market_labels(*r['score'])[m] for _,_,r in test]
        results[m]={'v1':metrics([x[k] for x in pred],ys),'reference':metrics([base]*len(ys),ys)}
    research[mode]={'eligible':len(cohort),'splits':[len(train),len(val),len(test)],'test_range':[test[0][0].isoformat(),test[-1][0].isoformat()],'markets':results}
# Separate diagnostic with fewer form requirements than V1.
def short_form(availability):
    output={}
    records=sorted(facts,key=lambda f:f['kickoff'])
    for t in records:
        hist=[f for f in records if availability(f)<t['kickoff']]
        home=[f['score'] for f in hist if f['teams']['home']==t['teams']['home']][-5:]
        away=[f['score'] for f in hist if f['teams']['away']==t['teams']['away']][-5:]
        if min(len(home),len(away))<5:
            continue
        l=(mean(s[0] for s in home)+mean(s[0] for s in away))/2
        r=(mean(s[1] for s in home)+mean(s[1] for s in away))/2
        output[t['event_id']]=score_model(max(.05,l),max(.05,r),0)
    return output

for mode,availability in (
    ('short_form_known_capture',lambda f:max(f['finished'],f['captured_at'])),
    ('short_form_final_score_kickoff_plus_7d_proxy',lambda f:f['kickoff']+timedelta(days=7)),
):
    lookup=short_form(availability)
    cohort=sorted((f['kickoff'].date(),f['event_id'],f) for f in facts if f['event_id'] in lookup)
    split=date_partitions(cohort)
    if not split:
        research[mode]={'eligible':len(cohort),'status':'INSUFFICIENT_TEMPORAL_COVERAGE'}
        continue
    train,val,test=split
    train=[r for r in train if availability(r[2])<val[0][2]['kickoff']]
    val=[r for r in val if availability(r[2])<test[0][2]['kickoff']]
    if len(train)<30 or not val:
        research[mode]={'eligible':len(cohort),'splits':[len(train),len(val),len(test)],'status':'INSUFFICIENT_EARLY_EXAMPLES'}
        continue
    results={}
    for m,k in KEYS.items():
        base=mean(market_labels(*r['score'])[m] for _,_,r in train)
        ys=[market_labels(*r['score'])[m] for _,_,r in test]
        ps=[lookup[e][k] for _,e,_ in test]
        def metrics(ps):
            bins=[[i for i,p in enumerate(ps) if min(9,int(p*10))==b] for b in range(10)]
            return {'brier':mean((p-y)**2 for p,y in zip(ps,ys)),
                    'log_loss':-mean(math.log(max(1e-12,p if y else 1-p)) for p,y in zip(ps,ys)),
                    'ece':sum(abs(sum(ps[i]-ys[i] for i in ix)) for ix in bins)/len(ys)}
        results[m]={'short_form_poisson':metrics(ps),'reference':metrics([base]*len(ys))}
    research[mode]={'eligible':len(cohort),'splits':[len(train),len(val),len(test)],
                   'test_range':[test[0][0].isoformat(),test[-1][0].isoformat()],'markets':results}
r={'cutoff':datetime.now(timezone.utc).isoformat(),'github_distinct_daily_payloads':git_count,'all_distinct_daily_payloads':len(data),'de2_distinct_fixtures':len(fixtures),'production_gate_counts':dict(counts),'blockers':dict(gates),'archive_sample_payloads':len(samples),'archive_de2_sample_rows':sum(x.get('competition')=='de.2' for x in sample_rows),'historical_facts':len(facts),'research':research}
p=Path('../ex-history-audit/report.json')
p.write_text(json.dumps(r,indent=2)+'\n')
(p.parent/'seal.json').write_text(json.dumps({'sha256':{n:hashlib.sha256((p.parent/n).read_bytes()).hexdigest() for n in ('report.json','run.py')}},indent=2)+'\n')
print(json.dumps(r,indent=2))
