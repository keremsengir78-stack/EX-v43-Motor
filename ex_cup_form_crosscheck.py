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


def review_cup_pairs(root, facts, cutoff, sources, lineages, observations, previous_reviews=None):
    """Replay both package bytes through the same trusted raw-lineage validator."""
    from ex_batch_evidence import form_review_key
    from ex_source_agreement import FIELDS, verify_archived_score_pair

    proof, statuses = {}, {}
    previous_reviews = previous_reviews or {}
    league_by_slug = {slug: league for league, slug in DOMESTIC_SLUGS.items()}
    locators = {item["sha256"]: item for pair in sources for item in (pair["primary"], pair["secondary"])}

    def load(source, url):
        item = locators[source["sha256"]]
        raw, stamp = load_source(root, item, cutoff)
        if (url != item["url"] or source["size"] != len(raw)
                or utc(source["retrieved_at"]) != stamp):
            raise ValueError("Lineage review locator differs from package capture")
        return raw, stamp

    for fact in facts:
        event = fact["event_id"]
        if event in proof:
            continue
        digests = {fact["source_sha256"], fact["crosscheck_sha256"]}
        pair = observations.get(event, ())
        if {item["source"]["sha256"] for item in pair} != digests or not digests <= lineages.keys():
            statuses.setdefault(event, "REVIEWED_PRODUCER_LINEAGE_MISSING")
            continue
        league = league_by_slug[fact["competition"]]
        expected = dict(fixture_id=event, league=league, home_team=fact["teams"]["home"],
                        away_team=fact["teams"]["away"], home_goals=fact["score"][0],
                        away_goals=fact["score"][1], kickoff_at=fact["kickoff"].isoformat().replace("+00:00", "Z"))
        key = form_review_key(expected, pair, lineages)
        prior = next((row for row in previous_reviews.get(event, ()) if key and row["key"] == key
                      and utc(row["checked_at"]) < cutoff and row["observations"] == list(pair)
                      and row["review"]["status"] == "CROSS_VERIFIED_INPUT"
                      and row["review"]["agreed_fixture"] == {field: expected[field] for field in FIELDS}), None)
        review = prior["review"] if prior else verify_archived_score_pair(
            pair, expected, cutoff.isoformat().replace("+00:00", "Z"), load, lineages)
        statuses[event] = review["status"]
        if review["status"] == "CROSS_VERIFIED_INPUT":
            observed = max(fact["captured_at"], *(utc(row["sealed_at"]) for row in pair),
                           *(utc(lineages[d]["reviewed_at"]) for d in digests))
            proof[event] = (observed, dict(league=league, kickoff=fact["kickoff"].isoformat(),
                                          teams=fact["teams"], score=list(fact["score"]),
                                          review=review, reused=prior is not None,
                                          receipt=prior or ({"key": key, "checked_at": cutoff.isoformat(),
                                                            "review": review, "observations": pair} if key else None)), None)
    return proof, statuses
