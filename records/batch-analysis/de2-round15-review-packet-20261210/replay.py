"""Offline replay of the five sealed live decisions at their original cutoffs."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

from ex_history_archive import HistoryArchive, utc
from run_ex_prospective_pipeline import forecast_rows, main
from ex_historical_features import market_labels
from ex_retrospective import window
from statistics import mean

archive, cache, output, inputs, settlements = map(Path, sys.argv[1:])
for day in ("2026-12-11", "2026-12-12"):
    engine = archive / "engine" / day
    rows = json.loads((engine / "daily-analysis.json").read_bytes())
    stamp = {row["as_of"] for row in rows}
    assert len(stamp) == 1
    cutoff = utc(stamp.pop())

    def offline_archive(directory, budget, fetch=None, clock=None):
        return HistoryArchive(directory, 0, clock=lambda: cutoff)

    def trace_rows(manifest, store, facts, now, **kwargs):
        result = forecast_rows(manifest, store, facts, now, **kwargs)
        available = [fact for fact in facts if fact["score"] is not None and fact["finished"]
                     and fact["finished"] <= fact["captured_at"] < now]
        labels = {row["event_id"]: market_labels(*row["score"]) for row in available}
        by_match = {}
        for row in kwargs["daily"]:
            if not row["live_evidence_window"]:
                continue
            fixture = row["fixture"]
            traces = {}
            for include_scoreboards in (False, True):
                traces = {}
                for side, club in fixture["team_ids"].items():
                    games = sorted(((r["kickoff"], "home" if r["teams"]["home"] == club else "away", r)
                                    for r in available if r["competition"] == "ger.2"
                                    and club in r["teams"].values()
                                    and r["event_id"] != fixture["event_id"]
                                    and (include_scoreboards or r.get("evidence_scope") != "ESPN_SCOREBOARD_RESEARCH")),
                                   key=lambda game: game[0])
                    score = window(games, labels, side, fixture["season"])[1]
                    if score is None:
                        break
                    venue = [game for game in games if game[1] == side]
                    windows = (venue[-5:], venue[-10:],
                               [g for g in games if g[2]["season"] == fixture["season"]],
                               [g for g in venue if g[2]["season"] == fixture["season"] - 1])
                    traces[side] = {"score": score, "windows": [[g[2]["event_id"] for g in w] for w in windows]}
                if set(traces) == {"home", "away"}:
                    break
            assert set(traces) == {"home", "away"}
            reproduced = {m: mean(traces[s]["score"][m] for s in traces) for m in traces["home"]["score"]}
            assert reproduced == {m:r["components"]["team_strength"]["score"] for m,r in row["component_research"].items()}
            events = {e for info in traces.values() for w in info["windows"] for e in w}
            by_match[fixture["event_id"]] = {"score": reproduced, "sides": traces, "uses_scoreboard_fallback": include_scoreboards,
                "facts": {r["event_id"]: {**{k:r.get(k) for k in ("score","teams","source_sha256","evidence_scope")},
                                         "kickoff":r["kickoff"].isoformat(),"available_at":r["captured_at"].isoformat()}
                          for r in available if r["event_id"] in events}}
        (output / f"{day}-strength-trace.json").write_text(json.dumps(by_match,indent=2)+"\n")
        return result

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
          patch("run_ex_prospective_pipeline.forecast_rows", trace_rows),
          patch("run_ex_prospective_pipeline.load_price_feeds", return_value=()),
          patch("run_ex_prospective_pipeline.collect_cup_history", return_value=([], [], [])),
          patch("socket.getaddrinfo", side_effect=AssertionError("Offline replay attempted network access"))):
        main()
