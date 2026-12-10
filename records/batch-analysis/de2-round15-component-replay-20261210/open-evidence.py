"""Refresh only the unresolved team context for the five exact fixtures."""
import json
from pathlib import Path
import sys

from ex_history_archive import HistoryArchive, paced_download
from ex_live_team_context import collect_live_team_context

original, target = map(Path, sys.argv[1:])
records = []
live = {m["event_id"] for m in json.loads((original / "components.json").read_bytes())["matches"] if m["live_window"]}
for day in ("2026-12-11", "2026-12-12"):
    capture = json.loads((original / "engine" / day / "capture.json").read_bytes())
    records.extend(row for row in capture["reports"]["de.2"]["records"] if row["event_id"] in live)
assert len(records) == len(live) == 5
archive = HistoryArchive(target / "context-cache", 2 * len(records), fetch=paced_download(.15))
observed = collect_live_team_context(archive, {"reports": {"de.2": {"records": records}}})
(target / "open-context.json").write_text(json.dumps({"queries": archive.requests, "fixtures": observed}, ensure_ascii=False, indent=2) + "\n")
