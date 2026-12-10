"""Offline replay of the five sealed live decisions at their original cutoffs."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

from ex_history_archive import HistoryArchive, utc
from run_ex_prospective_pipeline import main

archive, cache, output, inputs, settlements = map(Path, sys.argv[1:])
for day in ("2026-12-11", "2026-12-12"):
    engine = archive / "engine" / day
    rows = json.loads((engine / "daily-analysis.json").read_bytes())
    stamp = {row["as_of"] for row in rows}
    assert len(stamp) == 1
    cutoff = utc(stamp.pop())

    def offline_archive(directory, budget, fetch=None, clock=None):
        return HistoryArchive(directory, 0, clock=lambda: cutoff)

    argv = [
        "run_ex_prospective_pipeline.py", "--capture", str(engine / "capture.json"),
        "--league", "de.2", "--cache", str(cache), "--output-dir", str(output / day),
        "--historical-facts", str(inputs / "historical-facts/15008847334/historical-facts.jsonl"),
        "--domestic-packs", str(inputs / "ucl-domestic-research"),
        "--weekly-scoreboards", str(inputs / "weekly-capacity"), "--prior-settlements", str(settlements),
    ]
    for path in Path("evidence").glob("dfb-2026-27-matchday-*/fixtures.json"):
        argv.extend(("--official-calendar-package", str(path.parent)))
    for path in engine.glob("dfb-live-*/fixtures.json"):
        argv.extend(("--official-calendar-package", str(path.parent)))
    with (patch.object(sys, "argv", argv),
          patch("run_ex_prospective_pipeline.HistoryArchive", offline_archive),
          patch("run_ex_prospective_pipeline.load_price_feeds", return_value=()),
          patch("run_ex_prospective_pipeline.collect_cup_history", return_value=([], [], [])),
          patch("socket.getaddrinfo", side_effect=AssertionError("Offline replay attempted network access"))):
        main()
