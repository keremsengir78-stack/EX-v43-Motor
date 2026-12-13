import json, hashlib, urllib.request
from datetime import datetime, UTC
from pathlib import Path
out=Path('/workspace/work/ex-v1-dec13-run/window')
out.mkdir(exist_ok=True)
checks=json.loads(Path('records/batch-analysis/ex-six-query-gates-20261211/division-source-check.json').read_text())
rows=[]
for old in checks:
    try:
        with urllib.request.urlopen(old['url'],timeout=12) as response: raw=response.read()
        now=datetime.now(UTC)
        digest=hashlib.sha256(raw).hexdigest()
        (out/digest).write_bytes(raw)
        matches={}
        for event in json.loads(raw)['events']:
            kickoff=datetime.fromisoformat(event['date'].replace('Z','+00:00'))
            if kickoff>=now or event['season']['year']!=2026: continue
            for match in event['competitions']:
                if (match['status']['type']['name']!='STATUS_FULL_TIME'
                    or not any(c['team']['id']==old['club'] and c['homeAway']==old['side'] for c in match['competitors'])): continue
                matches[event['id']]=kickoff.isoformat()
        booked=set(old['completed_relevant_side_ids'])
        rows.append(dict(club=old['club'],side=old['side'],league=old['league'],url=old['url'],observed_at=now.isoformat(),sha256=digest,previous=len(booked),current=len(matches),new={k:matches[k] for k in sorted(set(matches)-booked)},missing=sorted(booked-set(matches))))
    except (OSError,KeyError,ValueError) as err:
        rows.append(dict(club=old['club'],error=str(err)))
(out/'report.json').write_text(json.dumps(rows,indent=2)+'\n')
