"""Offline DFB/ESPN form comparison. Outputs are excluded from production."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from ex_batch_evidence import APPROVED_FORM_OBSERVATIONS
from ex_history_archive import utc
from ex_official_calendar_intake import DFB_TEAMS
from research.official_result_candidate import dfb_results

TARGET_DIRECTIONS = {"401885024": {"home": "10382", "away": "269"},
                     "401885025": {"home": "2506", "away": "130"}}
TARGETS = set(TARGET_DIRECTIONS)
ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.2/summary?event="
PILOT_TEAMS = {**DFB_TEAMS, "sv-elversberg": "10388", "fortuna-duesseldorf": "9707",
               "preussen-muenster": "9867", "fc-schalke-04": "133", "sc-paderborn-07": "3307"}
MINIMUM = {"venue_last5": 5, "venue_last10": 10, "current_season": 1, "previous_season_venue": 1}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def sealed_report(path):
    raw = (path / "report.json").read_bytes()
    manifest = json.loads((path / "seal.json").read_bytes())["sha256"]
    if manifest["report.json"] != sha(raw):
        raise ValueError("Input report SHA-256 mismatch")
    return json.loads(raw), manifest


def decide(official, event, raw, source, cutoff):
    if official["league"] != "de.2":
        return "OUTSIDE_PILOT"
    if raw is None or source is None:
        return "ESPN_RAW_UNAVAILABLE"
    if (source["url"] != ESPN + event or sha(raw) != source["sha256"]
            or not utc(official["kickoff_at"]) < utc(source["observed_at"]) < cutoff):
        return "ESPN_SOURCE_OR_CUTOFF_INVALID"
    try:
        header = json.loads(raw)["header"]
        match, = header["competitions"]
        if header["id"] != event or match["id"] != event:
            return "ESPN_EVENT_ID_CONFLICT"
        dfb_season = int(official["source"]["url"].split("/")[-2].split("-")[0])
        if header["league"]["slug"] != "ger.2" or header["season"]["year"] != dfb_season:
            return "LEAGUE_OR_SEASON_CONFLICT"
        if utc(match["date"]) != utc(official["kickoff_at"]):
            return "UTC_KICKOFF_CONFLICT"
        sides = {row["homeAway"]: row for row in match["competitors"]}
        if len(match["competitors"]) != 2 or {
            side: row["team"]["id"] for side, row in sides.items()
        } != official["teams"]:
            return "DIRECTED_TEAM_ID_CONFLICT"
        status = match["status"]["type"]
        if status["name"] != "STATUS_FULL_TIME" or status["completed"] is not True:
            return "ESPN_NOT_REGULATION_FULL_TIME"
        score = [sides[side]["score"] for side in ("home", "away")]
        if any(not isinstance(value, str) or not value.isascii() or not value.isdecimal()
               for value in score):
            return "ESPN_SCORE_UNAVAILABLE"
        if tuple(map(int, score)) != tuple(official["score"]):
            return "REGULATION_SCORE_CONFLICT"
    except (KeyError, ValueError, TypeError, AttributeError):
        return "ESPN_FIELDS_MISSING_OR_INVALID"
    return "PILOT_ACCEPTED"


def load_accepted_pilot(path):
    """Open the sealed pilot as research input, never as a production review."""
    report, manifest = sealed_report(path)
    if report["scope"] != "DFB_ESPN_FORM_PILOT_ONLY":
        raise ValueError("Incorrect form pilot scope")
    for name, digest in manifest.items():
        entry = (path / name).resolve()
        if not entry.is_relative_to(path.resolve()) or sha(entry.read_bytes()) != digest:
            raise ValueError("Invalid form pilot package seal")
    return report, manifest["report.json"]


def current_pilot_windows(report, fixture, diagnostics, as_of, by_team):
    if fixture["league"] != "de.2" or fixture["event_id"] not in TARGETS:
        return None
    if (utc(fixture["kickoff_at"]) != utc("2026-12-11T17:30:00Z")
            or fixture["team_ids"] != TARGET_DIRECTIONS[fixture["event_id"]]):
        return None
    by_window = {}
    for side in ("home", "away"):
        samples = diagnostics.get(side, {}).get("form_sample_event_ids", {})
        history = {row["event_id"]: row for row in (by_team or {}).get(fixture["team_ids"][side], ())
                   if row["competition"] == "ger.2" and row["score"] is not None
                   and row["finished"] is not None and row["finished"] <= row["captured_at"] < as_of}
        for name, minimum in MINIMUM.items():
            ids = set(samples.get(name, []))
            missing = []
            for event in ids:
                row = report["events"].get(event, {})
                fact = history.get(event)
                if (row.get("pilot") != "ACCEPTED" or not fact
                        or fact["teams"] != row["dfb"]["teams"]
                        or fact["kickoff"] != utc(row["dfb"]["kickoff_at"])
                        or tuple(fact["score"]) != tuple(row["dfb"]["score"])
                        or
                        [fixture["event_id"], side, name] not in row["uses"] or
                        max(utc(row["dfb"]["source"]["captured_at"]),
                            utc(row["espn"]["observed_at"])) >= as_of):
                    missing.append(event)
            by_window[f"{side}:{name}"] = {
                "complete": len(ids) >= minimum and not missing,
                "missing_event_ids": sorted(missing, key=str),
            }
    return by_window


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("standard", "dfb", "espn", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--cutoff", required=True)
    args = parser.parse_args()
    cutoff = utc(args.cutoff)
    baseline, baseline_seal = sealed_report(args.standard)
    research, dfb_seal = sealed_report(args.dfb)
    sources = json.loads((args.espn / "sources.json").read_bytes())
    worklist = baseline["form_worklist"]
    output = args.output
    raw_folder = output / "espn"
    raw_folder.mkdir(parents=True, exist_ok=False)

    @lru_cache(maxsize=None)
    def parse_dfb(url, captured, digest):
        name = f"raw/{digest}.html"
        if dfb_seal.get(name) != digest:
            raise ValueError("DFB document absent from seal")
        return list(dfb_results((args.dfb / name).read_bytes(),
                                {"url": url, "captured_at": captured, "sha256": digest},
                                cutoff, team_crosswalk=PILOT_TEAMS))

    records, windows = {}, defaultdict(set)
    official_ids = set()
    for seed in research["form_records"]:
        event = seed["event"]
        if event in records:
            raise ValueError(f"Duplicate historical event: {event}")
        links = [tuple(link) for link in worklist[event]["uses"] if link[0] in TARGETS]
        if not links:
            raise ValueError(f"Event is unrelated to the pilot: {event}")
        for link in links:
            windows[link].add(event)
        expected = seed["official"]
        official_id = expected["official_event_id"]
        if official_id in official_ids:
            raise ValueError(f"Non-unique DFB event crosswalk: {official_id}")
        official_ids.add(official_id)
        locator = expected["source"]
        try:
            candidates = parse_dfb(locator["url"], locator["captured_at"], locator["sha256"])
            matches = [row for row in candidates if row["official_event_id"] == expected["official_event_id"]]
        except (OSError, ValueError):
            matches, reason = [], "DFB_RAW_MISSING_OR_INVALID"
        else:
            reason = "DFB_MATCH_MISSING_OR_AMBIGUOUS"
        source = sources.get(event)
        try:
            plain = args.espn / f"{event}.json"
            raw = None
            if source and "sha256" in source:
                raw = (plain.read_bytes() if plain.is_file()
                       else gzip.decompress((args.espn / "espn" / f"{event}.json.gz").read_bytes()))
        except OSError:
            raw = None
        if raw is not None and sha(raw) == source["sha256"]:
            (raw_folder / f"{event}.json.gz").write_bytes(gzip.compress(raw, mtime=0))
        if len(matches) == 1:
            official = matches[0]
            if any(official[key] != expected[key] for key in ("league", "teams", "kickoff_at")) or (
                    tuple(official["score"]) != tuple(expected["score"])):
                reason = "DFB_IDENTITY_OR_SCORE_CONFLICT_WITH_EVENT_CROSSWALK"
            else:
                reason = decide(official, event, raw, source, cutoff)
        # The production registry is unchanged. Both lanes have the same raw evidence.
        if event in APPROVED_FORM_OBSERVATIONS or worklist[event]["review_statuses"] != ["BLOCKED"]:
            raise ValueError("Approved production evidence changed. Re-run the standard intake before comparing.")
        records[event] = {"standard": "BLOCKED", "standard_reason": "form:reviewed_independent_pair_missing",
                          "pilot": "ACCEPTED" if reason == "PILOT_ACCEPTED" else "BLOCKED",
                          "pilot_reason": reason, "dfb": expected, "espn": source, "uses": links}

    accepted = {event for event, row in records.items() if row["pilot"] == "ACCEPTED"}
    window_rows = [{"fixture": fixture, "side": side, "window": window,
                    "required_events": len(events), "minimum": MINIMUM[window],
                    "standard_complete": False,
                    "pilot_complete": len(events) >= MINIMUM[window] and events <= accepted,
                    "pilot_missing": sorted(events - accepted)}
                   for (fixture, side, window), events in sorted(windows.items())]
    if len(records) != 108 or len(window_rows) != 16:
        raise ValueError("Pilot does not cover exactly 108 events and 16 windows")
    markets = []
    for row in baseline["market_rows"]:
        event = row["event"]
        if event not in TARGETS:
            continue
        complete = all(w["pilot_complete"] for w in window_rows if w["fixture"] == event)
        opens = datetime.fromisoformat(row["live_opens_trt"])
        kickoff = datetime.fromisoformat(row["kickoff_trt"])
        markets.append({"fixture": event, "market": row["market"], "standard_decision": row["production_decision"],
                        "standard_blockers": row["production_issues"], "pilot_form_complete": complete,
                        "pilot_live_decision": "NOT_RUN", "live_window_open": opens <= cutoff < kickoff,
                        "live_window_opens_trt": row["live_opens_trt"],
                        "pilot_form_blocker_closed": complete, "pilot_other_gates_retested": False,
                        "unretested_standard_blockers": row["production_issues"]})
    payload = {"scope": "DFB_ESPN_FORM_PILOT_ONLY", "cutoff_trt": cutoff.astimezone(
               ZoneInfo("Europe/Istanbul")).isoformat(), "main_queue_count": len(worklist),
               "input_seals": {"standard": baseline_seal["report.json"], "dfb": dfb_seal["report.json"]},
               "dfb_documents_parsed": parse_dfb.cache_info().currsize,
               "standard_accepted": 0, "pilot_accepted": len(accepted),
               "standard_complete_windows": 0, "pilot_complete_windows": sum(w["pilot_complete"] for w in window_rows),
               "reasons": dict(Counter(row["pilot_reason"] for row in records.values())),
               "events": records, "windows": window_rows, "markets": markets, "pilot_prematch_seals": 0}
    (output / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n")
    (output / "report.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    (output / "seal.json").write_text(json.dumps({"sha256": {
        str(f.relative_to(output)): sha(f.read_bytes())
        for f in sorted(output.rglob("*")) if f.is_file()
    }}, indent=2) + "\n")


if __name__ == "__main__":
    main()
