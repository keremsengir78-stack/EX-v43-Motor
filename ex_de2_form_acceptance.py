"""Verify the approved DFB and ESPN raw package for historical de.2 form."""

from datetime import datetime, timezone
from functools import lru_cache
import gzip
from pathlib import Path

from ex_history_archive import utc
from research.de2_form_pilot import PILOT_TEAMS, decide, load_accepted_pilot, sealed_report
from research.official_result_candidate import dfb_results

POLICY = "DE2_DFB_ESPN_FORM_V1"
ARCHIVES = Path(__file__).resolve().parent / "records" / "batch-analysis"


@lru_cache(maxsize=1)
def approved_results():
    """Replay both raw sources, retaining the later acquisition time."""
    espn = ARCHIVES / "de2-dfb-espn-form-pilot-20261208"
    dfb = ARCHIVES / "ex-final-form-dfb-replay-20261208"
    report, _ = load_accepted_pilot(espn)
    _, manifest = sealed_report(dfb)
    if manifest["report.json"] != report["input_seals"]["dfb"]:
        raise ValueError("DFB archive differs from the reviewed package")
    cutoff = datetime.fromisoformat(report["cutoff_trt"]).astimezone(timezone.utc)

    @lru_cache(maxsize=None)
    def officials(url, stamp, digest):
        filename = f"raw/{digest}.html"
        if manifest.get(filename) != digest:
            raise ValueError("DFB document is absent from the sealed package")
        return list(dfb_results((dfb / filename).read_bytes(),
                                {"url": url, "captured_at": stamp, "sha256": digest},
                                cutoff, team_crosswalk=PILOT_TEAMS))

    results = {}
    used_official_ids = set()
    for event, row in report["events"].items():
        if row["pilot"] != "ACCEPTED":
            continue
        expected = row["dfb"]
        source = expected["source"]
        official_id = expected["official_event_id"]
        matches = [result for result in officials(source["url"], source["captured_at"], source["sha256"])
                   if result["official_event_id"] == official_id]
        if len(matches) != 1 or official_id in used_official_ids:
            raise ValueError(f"Ambiguous DFB result for {event}")
        official = matches[0]
        raw = gzip.decompress((espn / "espn" / f"{event}.json.gz").read_bytes())
        if decide(official, event, raw, row["espn"], cutoff) != "PILOT_ACCEPTED":
            raise ValueError(f"Raw DFB/ESPN pair conflicts for {event}")
        used_official_ids.add(official_id)
        results[event] = (max(utc(source["captured_at"]), utc(row["espn"]["observed_at"])),
                          {"league": "de.2", "kickoff": official["kickoff_at"],
                           "teams": official["teams"], "score": official["score"],
                           "policy": POLICY, "dfb": source, "espn": row["espn"]})
    return results


def collect_missing_form(fixtures, facts, archive, cutoff, *, live, prior_pregame=None,
                         independent=None):
    """Resolve only events needed by the four form windows, keeping raw receipts."""
    import json
    from collections import defaultdict
    from datetime import timedelta

    from ex_daily_research import rolling_domestic
    from ex_history_archive import BudgetExhausted, HistoryArchive, atomic_write
    from ex_leagues import season_bounds
    from research.de2_form_pilot import ESPN

    accepted = dict(approved_results())
    independent = independent or {}
    by_team = defaultdict(list)
    by_event = {}
    for fact in facts:
        if fact["competition"] == "ger.2" and fact["score"] is not None:
            by_event[fact["event_id"]] = fact
            for team in fact["teams"].values():
                by_team[team].append(fact)

    needed = set()
    for fixture in fixtures:
        if utc(fixture["kickoff_at"]) <= cutoff:
            continue
        diagnostics = {}
        rolling_domestic({"league": "de.2", "team_ids": fixture["teams"]}, by_team,
                         cutoff, diagnostics=diagnostics, verified_results=independent,
                         de2_form_results=accepted)
        for side in diagnostics.values():
            for name, events in side.get("form_sample_event_ids", {}).items():
                confirmed = set(side.get("independent_results", {}).get(name, {}).get("confirmed_event_ids", []))
                confirmed.update(side.get("dfb_espn_form_results", {}).get(name, {}).get("confirmed_event_ids", []))
                needed.update(set(events) - confirmed)

    def identity(row):
        return utc(row["kickoff_at"]), row["teams"]["home"], row["teams"]["away"]

    def dfb_rows(raw, meta, at):
        return list(dfb_results(raw, {"url": meta["url"], "captured_at": meta["retrieved_at"],
                                      "sha256": meta["sha256"]}, at, team_crosswalk=PILOT_TEAMS))

    def verify(event, fact, official, raw, meta, at):
        source = {**meta, "observed_at": meta["retrieved_at"]}
        if tuple(official["score"]) != tuple(fact["score"]):
            return None, "HISTORICAL_SCORE_CONFLICT"
        result = decide(official, event, raw, source, at)
        if result != "PILOT_ACCEPTED":
            return None, result
        return (max(utc(official["source"]["captured_at"]), utc(source["observed_at"])),
                {"league": "de.2", "kickoff": official["kickoff_at"], "teams": official["teams"],
                 "score": official["score"], "policy": POLICY,
                 "dfb": official["source"], "espn": source}), None

    receipts, pending, reused = {}, {}, 0
    folders = [Path(archive.root) / "de2-form"]
    if prior_pregame:
        folders.extend(sorted(Path(prior_pregame).glob("*/pregame-cache/de2-form"), reverse=True))
    for event in sorted(needed):
        if not isinstance(event, str) or not event.isascii() or not event.isdecimal():
            continue
        fact = by_event[event]
        expected = fact["kickoff"], fact["teams"]["home"], fact["teams"]["away"]
        for folder in folders:
            try:
                receipt = json.loads((folder / f"{event}.json").read_bytes())
                store = HistoryArchive(folder.parent, 0, clock=archive.clock)
                dfb_meta, espn_meta = receipt["dfb"], receipt["espn"]
                dfb_raw, _ = store._load(dfb_meta, dfb_meta["url"])
                espn_raw, _ = store._load(espn_meta, ESPN + event)
                matches = [row for row in dfb_rows(dfb_raw, dfb_meta, cutoff)
                           if identity(row) == expected]
                if len(matches) != 1:
                    continue
                proof, _ = verify(event, fact, matches[0], espn_raw, espn_meta, cutoff)
                if proof:
                    if folder != folders[0]:
                        for raw, meta in ((dfb_raw, dfb_meta), (espn_raw, espn_meta)):
                            archive.import_capture(meta["url"], raw, utc(meta["retrieved_at"]), meta["sha256"])
                        atomic_write(folders[0] / f"{event}.json", json.dumps(receipt).encode())
                    accepted[event] = proof
                    reused += 1
                    break
            except (OSError, ValueError, KeyError, TypeError):
                continue
        else:
            pending[event] = "AWAITING_DFB_ESPN_PAIR"

    # Fetch each matchday once for the whole batch. The season boundaries are
    # the same as in form selection. Prefer rounds nearest reviewed matches.
    planned = defaultdict(dict)
    if live:
        for event in pending:
            fact = by_event[event]
            season = season_bounds("de.2", fact["kickoff"].date())[0].year
            planned[season][event] = (fact["kickoff"], fact["teams"]["home"], fact["teams"]["away"])
    # At most one ESPN summary per unique event and one DFB page per round.
    if live:
        archive.budget = max(archive.budget, len(pending) + 34 * len(planned))
    for season, targets in sorted(planned.items(), reverse=True):
        base = f"https://datencenter.dfb.de/datencenter/2-bundesliga/{season}-{season + 1}/"
        anchors = [(utc(proof["kickoff"]), int(proof["dfb"]["url"].rsplit("/", 1)[1]))
                   for _, proof in accepted.values() if proof["dfb"]["url"].startswith(base)]
        estimates = [round_number + (stamp - anchor).days / 7
                     for stamp, _, _ in targets.values()
                     for anchor, round_number in sorted(anchors, key=lambda pair: abs(pair[0] - stamp))[:1]]
        for number in sorted(range(1, 35), key=lambda n: min((abs(n - x) for x in estimates), default=n)):
            remaining = {event: key for event, key in targets.items()
                         if pending.get(event) == "AWAITING_DFB_ESPN_PAIR"}
            if not remaining:
                break
            url = base + str(number)
            try:
                raw, dfb_meta = archive.get(url, lambda data, _: data, max_age=timedelta(hours=6))
                rows = dfb_rows(raw, dfb_meta, archive.clock() + timedelta(microseconds=1))
            except (OSError, ValueError, BudgetExhausted) as error:
                if isinstance(error, BudgetExhausted) or getattr(error, "code", None) in {403, 429}:
                    for event in remaining:
                        pending[event] = f"DFB_{getattr(error, 'code', None) or 'BUDGET_EXHAUSTED'}"
                    break
                continue
            for event, key in remaining.items():
                matches = [row for row in rows if identity(row) == key]
                if not matches:
                    continue
                if len(matches) > 1:
                    pending[event] = "AMBIGUOUS_DFB_RESULT"
                    continue
                try:
                    espn_raw, espn_meta = archive.get(ESPN + event, lambda data, _: data,
                                                     max_age=timedelta(hours=6))
                    proof, issue = verify(event, by_event[event], matches[0], espn_raw, espn_meta,
                                          archive.clock() + timedelta(microseconds=1))
                except (OSError, ValueError, BudgetExhausted) as error:
                    pending[event] = f"ESPN_{getattr(error, 'code', None) or type(error).__name__}"
                    continue
                if not proof:
                    pending[event] = issue
                    continue
                receipt = {"dfb": dfb_meta, "espn": espn_meta}
                atomic_write(folders[0] / f"{event}.json", json.dumps(receipt).encode())
                accepted[event] = proof
                receipts[event] = receipt
                del pending[event]
    return accepted, {"needed": len(needed), "reused": reused, "new": len(receipts),
                      "pending": pending, "requests": archive.requests}
