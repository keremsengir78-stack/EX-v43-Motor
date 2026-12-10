"""Cross-check ESPN and OpenFootball domestic season files for cup research."""
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from ex_cup_team_history import DOMESTIC_SLUGS, schedule_facts
from ex_history_archive import utc
from ex_leagues import season_bounds


def load_source(root, meta, cutoff):
    name = meta["sha256"]
    if len(name) != 64 or any(c not in "0123456789abcdef" for c in name):
        raise ValueError("Invalid source digest")
    path = root / "raw" / name
    raw = path.read_bytes()
    stamp = utc(meta["observed_at"])
    if hashlib.sha256(raw).hexdigest() != name or stamp >= cutoff:
        raise ValueError("Source hash or observation cutoff mismatch")
    return raw, stamp


def match_season(root, pair, cutoff):
    club, league, season = (pair[key] for key in ("club", "league", "season"))
    primary, secondary = pair["primary"], pair["secondary"]
    slug = DOMESTIC_SLUGS[league]
    if primary["url"] != (f"https://site.api.espn.com/apis/site/v2/sports/soccer/"
                          f"{slug}/teams/{club}/schedule?season={season}"):
        raise ValueError("ESPN URL does not identify this team and season")
    archive = urlsplit(secondary["url"])
    if (archive.scheme != "https" or archive.netloc != "raw.githubusercontent.com"
            or not archive.path.startswith("/openfootball/football.json/")
            or not archive.path.endswith(f"/{season}-{(season+1)%100:02d}/{league}.json")):
        raise ValueError("OpenFootball URL does not identify this league and season")
    aliases = pair["aliases"]
    if (not isinstance(club, str) or not club.isdecimal()
            or any(not isinstance(v, str) or not v.isdecimal() for v in aliases.values())
            or len(set(aliases.values())) != len(aliases) or club not in aliases.values()):
        raise ValueError("Explicit unique source team bindings are required")
    espn_raw, seen = load_source(root, primary, cutoff)
    open_raw, open_seen = load_source(root, secondary, cutoff)
    tz = ZoneInfo(pair["timezone"])
    results = {}
    for game in json.loads(open_raw)["matches"]:
        home, away = (aliases.get(game[key]) for key in ("team1", "team2"))
        if not home or not away or home == away or club not in (home, away):
            continue
        score = (game.get("score") or {}).get("ft")
        if (not isinstance(score, list) or len(score) != 2
                or any(type(n) is not int or not 0 <= n <= 30 for n in score)):
            continue
        day = date.fromisoformat(game["date"])
        if season_bounds(league, day)[0].year != season:
            continue
        time = game.get("time")
        if not time:
            continue
        kickoff = datetime.fromisoformat(f"{day}T{time}")
        if kickoff.tzinfo is not None:
            raise ValueError("Expected a local OpenFootball kickoff")
        local = kickoff.replace(tzinfo=tz)
        if local.utcoffset() != local.replace(fold=1).utcoffset():
            continue
        key = (home, away, local.astimezone(timezone.utc))
        if key in results:
            results[key] = None
        else:
            results[key] = tuple(score)
    accepted = []
    observed = max(seen, open_seen)
    for fact in schedule_facts(espn_raw, seen, club, league, season):
        key = (fact["teams"]["home"], fact["teams"]["away"], fact["kickoff"])
        if fact["kickoff"] + timedelta(minutes=90) > open_seen or results.get(key) != fact["score"]:
            continue
        accepted.append({**fact, "captured_at": observed, "source_sha256": primary["sha256"],
                         "crosscheck_sha256": secondary["sha256"]})
    return accepted


def collect_crosschecked(root, manifest, cutoff, gaps):
    if root is None or not gaps:
        return [], []
    teams = {club for league in ("UCL", "UEL", "UECL")
             for item in manifest["reports"].get(league, {}).get("records", [])
             for club in item["teams"].values()}
    facts, report, attempted = [], [], set()
    for pair in json.loads((root / "pairs.json").read_bytes()):
        club = pair["club"]
        if club not in gaps or club not in teams:
            continue
        key = (club, pair["league"], pair["season"])
        if key in attempted:
            raise ValueError(f"Duplicate configured cup form pair {key}")
        attempted.add(key)
        item = {key: pair[key] for key in ("club", "league", "season", "primary", "secondary")}
        try:
            rows = match_season(root, pair, cutoff)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            report.append({**item, "matches": 0, "reason": str(exc)})
            continue
        facts.extend(rows)
        report.append({**item, "matches": len(rows), "scope": "RESEARCH_ONLY"})
    return facts, report
