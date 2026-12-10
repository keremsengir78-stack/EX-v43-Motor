"""Research form for clubs that entered a different division this season."""
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from statistics import mean

from ex_engine import W
from ex_leagues import season_bounds
from ex_history_archive import utc
from ex_performance_v1 import DOMESTIC, KEYS, SUPPORT, intensity, score_model

MODEL = "DIVISION-TRANSITION-POISSON-V1"
TIERS = {"de.1": ("DE", 1), "de.2": ("DE", 2), "de.3": ("DE", 3),
         "en.1": ("EN", 1), "en.2": ("EN", 2), "nl.1": ("NL", 1), "nl.2": ("NL", 2)}
SLUGS = DOMESTIC | SUPPORT | {"ger.3": "de.3"}
MIN_LEAGUE_ROWS = 30


def available(fact, cutoff):
    return (fact["competition"] in SLUGS and fact.get("score") is not None
            and fact.get("finished") and fact.get("captured_at")
            and fact["kickoff"] < fact["finished"] <= fact["captured_at"] < cutoff)


def rates(rows, side):
    scored = 0 if side == "home" else 1
    return tuple(mean(row["score"][i] for row in rows) for i in (scored, 1 - scored))


def team_form(pools, team, side, league, day):
    start, prev = season_bounds(league, day)
    memberships = {
        competition for competition, rows in pools.items()
        if TIERS.get(competition, (None, None))[0] == TIERS[league][0]
        and any(prev <= r["kickoff"].date() < start and team in r["teams"].values() for r in rows)
    }
    if len(memberships) != 1:
        return {"status": "PREVIOUS_DIVISION_MISSING_OR_AMBIGUOUS"}
    prior_league, = memberships
    direction = ("UNCHANGED" if prior_league == league else
                 "PROMOTED" if TIERS[league][1] < TIERS[prior_league][1] else "RELEGATED")
    result = dict(current_league=league, previous_league=prior_league, transition=direction)
    current = [r for r in pools.get(league, ()) if start <= r["kickoff"].date() < day]
    previous = [r for r in pools[prior_league] if prev <= r["kickoff"].date() < start]
    played = [r for r in current if team in r["teams"].values()]
    venue = [r for r in played if r["teams"][side] == team]
    old_venue = [r for r in previous if r["teams"][side] == team]
    # Same-division windows can span seasons. Cross-division windows keep the
    # new league's recent matches apart from the previous-division component.
    recent = sorted(venue + (old_venue if direction == "UNCHANGED" else []),
                    key=lambda r: (r["kickoff"], r["event_id"]))
    windows = (recent[-5:], recent[-10:], played, old_venue)
    result["samples"] = {name: [r["event_id"] for r in rows] for name, rows in
                         zip(("last5", "last10", "current", "previous_venue"), windows, strict=True)}
    if not old_venue or len(recent) < 10 or not played:
        return {**result, "status": "INCOMPLETE_FORM"}
    season_rate = tuple(mean(r["score"][i if r["teams"]["home"] == team else 1 - i]
                             for r in played) for i in (0, 1))
    prior_rate = rates(old_venue, side)
    result["previous_venue_rates"] = prior_rate
    if direction != "UNCHANGED":
        if min(len(current), len(previous)) < MIN_LEAGUE_ROWS:
            return {**result, "status": "INSUFFICIENT_LEAGUE_REFERENCE"}
        old_rates, new_rates = rates(previous, side), rates(current, side)
        if min(old_rates) <= 0:
            return {**result, "status": "INVALID_LEAGUE_REFERENCE"}
        prior_rate = tuple(p * n / o for p, n, o in zip(prior_rate, new_rates, old_rates, strict=True))
        result.update(league_reference_counts=[len(previous), len(current)], adjusted_previous_venue_rates=prior_rate)
    parts = [rates(recent[-5:], side), rates(recent[-10:], side), season_rate, prior_rate]
    return {**result, "status": "READY", "rates": tuple(sum(w * r[i] for w, r in zip(W, parts, strict=True))
                                                       for i in (0, 1))}


@lru_cache(maxsize=1)
def reviewed_cottbus_history():
    root = Path(__file__).resolve().parents[1] / "records/batch-analysis/ex-form-06-08-12-20261209"
    seal = json.loads((root / "seal.json").read_bytes())
    raw = (root / "report.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != seal["sha256"]["report.json"]:
        raise ValueError("Cottbus form report does not match its seal")
    stamp = utc(seal["sealed_at"])
    scores = json.loads(raw)["cottbus"]["cross_verified_previous_3_liga_away"]
    for name in {"raw/bl3.raw.gz", *(f'raw/dfb3-{row["round"]}.raw.gz' for row in scores)}:
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != seal["sha256"][name]:
            raise ValueError("Cottbus source does not match its seal")
    # The reviewed DFB fixture calendar binds Energie Cottbus to ESPN ID 123.
    return tuple(dict(source_sha256=seal["sha256"]["report.json"], event_id=f'dfb:{row["dfb_event"]}', competition="ger.3",
                      kickoff=utc(row["kickoff"]), score=tuple(row["score"]),
                      captured_at=stamp, finished=stamp,
                      teams={"home": f'dfb:{row["teams"][0]}', "away": "123"}) for row in scores)


def forecast_transitions(facts, targets):
    for target in targets:
        league = DOMESTIC.get(target["competition"])
        if league not in TIERS:
            continue
        pools = defaultdict(list)
        extra = reviewed_cottbus_history() if "123" in target["teams"].values() and league == "de.2" else ()
        # A matching ESPN result takes precedence over the separately keyed archive.
        indexed = {(r["competition"], r["kickoff"], r["teams"]["away"]) for r in facts
                   if available(r, target["as_of"])}
        supplemental = [r for r in extra if (r["competition"], r["kickoff"], r["teams"]["away"]) not in indexed]
        for fact in (*facts, *supplemental):
            if available(fact, target["as_of"]) and fact["event_id"] != target["event_id"]:
                pools[SLUGS[fact["competition"]]].append(fact)
        sides = {side: team_form(pools, team, side, league, target["kickoff"].date())
                 for side, team in target["teams"].items()}
        if not any(v.get("transition") in {"PROMOTED", "RELEGATED"} for v in sides.values()):
            continue
        used_events = {event for v in sides.values() for event in v.get("samples", {}).get("previous_venue", ())}
        result = {"model": MODEL, "sides": sides, "markets": None, "scope": "RESEARCH_ONLY",
                  "supplemental_source_sha256": sorted({r["source_sha256"] for r in supplemental
                                                        if r["event_id"] in used_events})}
        if all(v["status"] == "READY" for v in sides.values()):
            home, away = sides["home"]["rates"], sides["away"]["rates"]
            grid = score_model(intensity(mean((home[0], away[1]))), intensity(mean((away[0], home[1]))), 0)
            result.update(markets={m: grid[k] for m, k in KEYS.items()}, draw=grid["draw"])
        yield target["event_id"], result
