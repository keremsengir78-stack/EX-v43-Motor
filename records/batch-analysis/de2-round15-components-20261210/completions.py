import json, sys
from datetime import timedelta
from pathlib import Path
from ex_component_workload_recovery import completion_tasks, collect_completions
from ex_history_archive import HistoryArchive, utc
from ex_retrospective import settled_facts
base=Path(sys.argv[1])
rows=[row for path in sorted((base/'run').glob('*/daily-analysis.json')) for row in json.loads(path.read_bytes()) if row['live_evidence_window']]
archive=HistoryArchive(base/'completions-cache',40)
cutoff=archive.clock()
tasks=completion_tasks(rows,set(),cutoff)
found,errors=collect_completions(tasks,archive)
for key, entry in found.items():
    fact, source = entry["fact"], entry["source"]
    raw, captured = archive._load(source, source["url"])
    settled = settled_facts(json.loads(raw), {**fact, "kickoff_at": fact["kickoff"]}, captured.isoformat())
    fact["finish_basis"] = settled.get("terminal_source")
    fact["finished_or_completed_capture_at"] = settled["finished"].isoformat() if settled["finished"] else None
targets={}
for row in rows:
    fixture=row['fixture']
    by_side={}
    for side,context in row['observed_inputs']['workload'].items():
        events={event['event_id'] for event in (context.get('source_recent_schedule') or {}).get('matches_shown',[]) if utc(fixture['kickoff_at'])-timedelta(days=14)<=utc(event['kickoff_at'])<cutoff}
        by_side[side]={'schedule_count':len(events),'fresh_completed':sorted(events&found.keys()),'unresolved':sorted(events&errors.keys()),'already_in_daily':[x['event_id'] for x in context['completion_observations']]}
    targets[fixture['event_id']]=by_side
(base/'completion-review.json').write_text(json.dumps({'found':found,'errors':errors,'targets':targets},ensure_ascii=False,indent=2)+'\n')
