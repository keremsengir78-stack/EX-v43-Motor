"""Create and settle a prospective research ledger using immutable archive inputs."""

import argparse
from collections import Counter
import datetime as dt
import json
from pathlib import Path
from statistics import mean
import sys
from urllib.parse import urlsplit

from ex_price_feeds import (PRICE_BOOK_TARGET, PRICE_WINDOW, capture_price_feeds,
                            eligible_book_quotes, fixture_quotes, load_price_feeds,
                            remember_price_captures, reuse_price_captures)
from ex_odds_api_prices import capture as capture_backup_prices
from ex_evidence_store import artifact_base_name
from ex_cup_form_crosscheck import collect_crosschecked, review_cup_pairs
from ex_cup_team_history import collect_cup_history, reviewed_schedule_plan
from ex_daily_official import BELGIUM_CALENDAR, belgian_links, belgian_match_hint, league_reviews, UEFA_NEW_CUPS, UEFA_BRIEFINGS, cup_fixture_index, cup_briefing_index
from ex_batch_evidence import (APPROVED_FORM_LINEAGES, APPROVED_FORM_OBSERVATIONS, batch_source_loader,
                               form_evidence_batch, prior_form_reviews)
from ex_context_evidence import APPROVED_CONTEXT_REVIEWS, reviewed_context
from ex_live_team_context import collect_live_team_context
from ex_daily_research import daily_analysis, domestic_snapshot
from ex_decision import MARKETS, WEIGHTS, weighted_evidence
from ex_espn_provider import ESPN_LEAGUES
from ex_historical_features import market_labels
from ex_history_archive import BudgetExhausted, HistoryArchive, atomic_write, paced_download, source_error, utc
from ex_performance_v1 import EUROPE
from ex_leagues import APPROVED_LEAGUES, CUP_HISTORY_SLUGS, UEFA_CUPS
from ex_history_sources import ESPN, match_detail, teams, validated_team_minutes
from ex_model_challengers import compare_calibration
from ex_official_calendar import calendar_fixtures
from run_ex_official_sources import ALTERNATE_CALENDARS, checked, read_evidence
from ex_rolling_scoreboards import archived_domestic_boards, scoreboard_facts
from ex_retrospective import observed_season, settled_facts, window, workload
from run_ex_prematch_archive import LIVE_WINDOW, RESEARCH_WINDOW, prematch_fixtures, summary
from run_ucl_matchday_inputs import fractional_research_quotes, market_quotes, observed_load
from run_ex_prospective_validation import evaluate, join_holdout, read_rows
from run_ex_retrospective import load_facts

# Code-reviewed ingestion and component approvals keyed by (league, event_id).
# Provider payloads and capture manifests cannot register production evidence.
APPROVED_PREMATCH_REVIEWS = {}


def jsonl(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()


def portable_facts(path):
    """Restore normalized facts emitted by the hash-verifying raw replay."""
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    if not rows or len({r["event_id"] for r in rows}) != len(rows):
        raise ValueError("Empty or duplicate historical facts")
    for row in rows:
        for field in ("kickoff", "captured_at", "finished"):
            if row[field] is not None:
                row[field] = utc(row[field])
        if row["score"] is not None:
            row["score"] = tuple(row["score"])
    return rows


def cup_fixture_chain(archive, league, day, cutoff_count):
    path, url = UEFA_NEW_CUPS[league]

    def dated_index(index):
        fixtures = {entry for entry in index if entry[0].date().isoformat() == day}
        if len(fixtures) < cutoff_count:
            raise ValueError("Incomplete dated UEFA fixture list")
        return fixtures

    sources = [(url, lambda raw: cup_fixture_index(raw, path))]
    briefing = UEFA_BRIEFINGS.get(day, {}).get(league)
    if briefing:
        sources.append((briefing, lambda raw: cup_briefing_index(raw, path, day)))
    errors = []
    for source, parse in sources:
        try:
            evidence = archive.get(source, lambda raw, _: dated_index(parse(raw)),
                                   max_age=dt.timedelta(hours=1), content_schema="dated-uefa-fixtures-v1")
            return evidence, errors
        except (OSError, ValueError, TypeError, KeyError, AttributeError, BudgetExhausted) as exc:
            errors.append(source_error("uefa_cup_fixtures", source, exc))
    return None, errors


def market_quote_chain(board_odds, board, payload, summary_source, kickoff, *, as_of=None, target_books=1):
    """Read secondary payloads until each market reaches its bookmaker target."""
    quotes, attempts = [], []
    for field, values, source in (
        ("board", board_odds, board),
        ("summary.odds", payload.get("odds"), summary_source),
        ("summary.pickcenter", payload.get("pickcenter"), summary_source),
    ):
        missing = set(MARKETS) - ({market for market in MARKETS
                                   if len(eligible_book_quotes(quotes, market, as_of.isoformat())) >= target_books}
                                  if as_of is not None else {quote["market"] for quote in quotes})
        if not missing:
            break
        lines, opening_lines, catalog = set(), set(), set()
        parsed = market_quotes(values, source, kickoff, observed_lines=lines,
                               opening_lines=opening_lines, catalog=catalog)
        research = [offer for offer in fractional_research_quotes(values, source)
                    if offer["market"] in missing and utc(offer["observed_at"]) < utc(kickoff)
                    and (as_of is None or utc(offer["observed_at"]) < as_of)]
        research_markets = {offer["market"] for offer in research}
        found = [quote for quote in parsed if quote["market"] in missing
                 and utc(kickoff) - PRICE_WINDOW <= utc(quote["observed_at"])
                 and (as_of is None or utc(quote["observed_at"]) < as_of)]
        reasons = {}
        for market in sorted(missing - {quote["market"] for quote in found}):
            if not values:
                reason = "EMPTY_PAYLOAD"
            elif not isinstance(values, list):
                reason = "INVALID_PAYLOAD"
            elif any(quote["market"] == market for quote in parsed):
                reason = "TIMESTAMP_OUTSIDE_ANALYSIS"
            elif market in catalog:
                reason = "EXACT_MARKET_PRICE_UNVERIFIED"
            elif market in research_markets:
                reason = "EXACT_MARKET_RESEARCH_PRICE_ONLY"
            elif market == "2.5_UST" and "o2.5" in opening_lines:
                reason = "EXACT_TOTAL_OPENING_ONLY"
            elif market == "2.5_UST" and lines:
                reason = "WRONG_TOTAL_LINE"
            else:
                reason = "NO_VALID_EXACT_MARKET"
            reasons[market] = reason
        quotes.extend(found)
        attempts.append({"payload": field, "requested_markets": sorted(missing),
                         "found_markets": sorted({quote["market"] for quote in found}),
                         "unresolved": reasons, "observed_total_lines": sorted(lines),
                         "observed_opening_total_lines": sorted(opening_lines),
                         "exact_catalog_markets": sorted(missing & (catalog | research_markets)),
                         "research_only_quotes": research,
                         "source": source["url"], "observed_at": source["retrieved_at"]})
    return quotes, attempts


def missing_live_prices(manifest, archive, feeds, cutoff):
    pending = []
    for league, report in manifest["reports"].items():
        if not report["records"]:
            continue
        try:
            raw, _ = archive._load(report["board"], report["board"]["url"])
            events = {event["id"]: event for event in json.loads(raw)["events"]}
        except (OSError, ValueError, KeyError, TypeError):
            continue
        for item in report["records"]:
            kickoff = utc(item["kickoff_at"])
            if not kickoff - PRICE_WINDOW <= cutoff < kickoff:
                continue
            try:
                event = events[item["event_id"]]
                match, = event["competitions"]
                raw, _ = archive._load(item["source"], item["source"]["url"])
                payload = json.loads(raw)
                fixture = {"event_id": item["event_id"], "league": league, "kickoff_at": item["kickoff_at"],
                           **{r["homeAway"]: r["team"]["displayName"] for r in match["competitors"]}}
                initial, _ = market_quote_chain(match.get("odds") or event.get("odds"), report["board"],
                                               payload, item["source"], item["kickoff_at"], as_of=cutoff,
                                               target_books=PRICE_BOOK_TARGET)
                additional, _ = fixture_quotes(feeds, fixture, cutoff.isoformat())
                missing = {market for market in MARKETS if not eligible_book_quotes(initial + additional, market, cutoff.isoformat())}
                if missing:
                    pending.append((fixture, missing))
            except (OSError, ValueError, KeyError, TypeError, StopIteration):
                continue
    return pending


def forecast_rows(manifest, cache, facts, now, *, daily=None, domestic=None, component_model=None, weather=None, cup_sources=None, accepted_reviews=None, verified_results=None, reviewed_source_loader=None, calendar_intake=None, form_pilot=None, de2_form_results=None, price_feeds=()):
    if accepted_reviews is None:
        accepted_reviews = APPROVED_PREMATCH_REVIEWS
    available = [fact for fact in facts if fact["score"] is not None and fact["finished"]
                 and fact["finished"] <= fact["captured_at"] < now]
    labels = {row["event_id"]: market_labels(*row["score"]) for row in available}
    by_team, domestic_teams = {}, {}
    for row in available:
        for club in row["teams"].values():
            domestic_teams.setdefault(club, []).append(row)
            if row.get("evidence_scope") != "ESPN_SCOREBOARD_RESEARCH":
                by_team.setdefault(club, []).append(row)
    rows, skipped = [], []
    load_reviewed_source = reviewed_source_loader or batch_source_loader(cache._load)
    try:
        belgian = archived_belgian_links(manifest, cache, now)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        belgian = {}
        skipped.append(source_error("optional_belgian_calendar", BELGIUM_CALENDAR, exc))
    for league, report in manifest["reports"].items():
        competition = ESPN_LEAGUES[league]
        board_url = f"{ESPN}/{competition}/scoreboard?dates={manifest['day'].replace('-', '')}"
        try:
            board_source = report["board"]
            board_raw, board_at = cache._load(board_source, board_url)
            events = {event["id"]: event for event in json.loads(board_raw)["events"]}
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            skipped.append({"league": league, **source_error("research_board", board_url, exc)})
            continue
        for fixture in report["records"]:
            event_id = fixture["event_id"]
            summary_url = f"{ESPN}/{competition}/summary?event={event_id}"
            try:
                event = events[event_id]
                kickoff = utc(fixture["kickoff_at"])
                (match,) = event["competitions"]
                if (match["id"] != event_id or utc(match["date"]) != kickoff
                        or teams(match) != fixture["teams"] or event["status"]["type"]["state"] != "pre"):
                    raise ValueError("Board does not corroborate fixture")
                source = fixture["source"]
                if source["url"] != f"{ESPN}/{competition}/summary?event={event_id}":
                    raise ValueError("Summary URL does not match fixture")
                raw, captured = cache._load(source, source["url"])
                observed = summary(raw, captured, event_id, kickoff, fixture["teams"])
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                skipped.append({"event_id": event_id, "league": league,
                                **source_error("research_fixture", summary_url, exc)})
                continue
            season, season_basis = observed_season(competition, kickoff, event.get("season", {}).get("year"))
            if not max(captured, board_at) < now < kickoff or type(season) is not int:
                skipped.append({"event_id": event_id, "reason": "TIME_OR_SEASON_UNAVAILABLE"})
                continue
            teams_features = []
            for side in ("home", "away"):
                club = fixture["teams"][side]
                history = [{**row, "index_team": club} for row in by_team.get(club, ()) if row["event_id"] != event_id]
                league_rows = [(row["kickoff"], "home" if row["teams"]["home"] == club else "away", row)
                               for row in history if row["competition"] == competition]
                short, strength = window(sorted(league_rows, key=lambda row: row[0]), labels, side, season)
                context, minutes = workload(history, kickoff)
                teams_features.append((short, strength, context, minutes))
            home, away = teams_features
            archived_score_window = None
            if league in {"de.2", "nl.2"}:
                score_windows = []
                for side, club in fixture["teams"].items():
                    valid = [(r["kickoff"], "home" if r["teams"]["home"] == club else "away", r)
                             for r in domestic_teams.get(club, ()) if r["competition"] == competition
                             and r["finished"] < kickoff]
                    score_windows.append(window(sorted(valid, key=lambda item: item[0]), labels, side, season)[1])
                if len(score_windows) == 2 and all(score_windows):
                    archived_score_window = {m: mean(part[m] for part in score_windows) for m in MARKETS}
            players = {side["homeAway"]: side["team"]["displayName"] for side in match["competitors"]}
            short = {m: mean((home[0][m], away[0][m])) for m in MARKETS} if home[0] and away[0] else None
            strength = ({m: mean((home[1][m], away[1][m])) for m in MARKETS}
                        if home[1] and away[1] else None)
            if daily is not None:
                # Rebuild the venue windows from source rows when auditing this path.
                replay = []
                if short is not None:
                    for side in ("home", "away"):
                        club = fixture["teams"][side]
                        samples = [(r["kickoff"], "home" if r["teams"]["home"] == club else "away", r)
                                   for r in by_team.get(club, ()) if r["competition"] == competition
                                   and r["event_id"] != event_id]
                        replay.append(window(sorted(samples, key=lambda r: r[0]), labels, side, season)[0])
                consistent = bool(replay) and all(short[m] == mean((replay[0][m], replay[1][m])) for m in MARKETS)
                identity = {"event_id": event_id, "date": kickoff.date().isoformat(), "league": league,
                            "kickoff_at": kickoff.isoformat(), **players, "team_ids": fixture["teams"],
                            "season": season, "season_basis": season_basis,
                            "fixture_source": board_source["url"], "fixture_checked_at": board_at.isoformat()}
                payload = json.loads(raw)
                workload_issue = None
                try:
                    source_load = observed_load({"lastFiveGames": payload.get("lastFiveGames") or []},
                                                fixture["teams"].values(), now, kickoff)
                except (ValueError, KeyError, TypeError, AttributeError) as exc:
                    source_load = {}
                    workload_issue = source_error("optional_recent_schedule", source["url"], exc)
                side_load = {}
                for side, feature in zip(("home", "away"), teams_features, strict=True):
                    context, minutes = feature[2:]
                    recent = [row for row in by_team.get(fixture["teams"][side], ())
                              if row["event_id"] != event_id
                              and dt.timedelta() < kickoff - row["kickoff"] <= dt.timedelta(days=14)]
                    timed = [{"event_id": row["event_id"], "competition": row["competition"],
                              "kickoff_at": row["kickoff"].isoformat(),
                              "completion_upper_bound": row["finished"].isoformat(),
                              "completion_provenance": row.get("terminal_source"),
                              "available_at": row["captured_at"].isoformat(),
                              "source_sha256": row.get("source_sha256")}
                             for row in sorted(recent, key=lambda row: row["kickoff"])]
                    side_load[side] = {
                        "completed_match_count_14d_archived": round(context[1] * 5) if context else None,
                        "rest_hours_since_archived_full_time_capped_at_336": round(context[0] * 336, 2) if context else None,
                        "validated_minutes_proxy_available": minutes is not None,
                        "source_recent_schedule": source_load.get(fixture["teams"][side]),
                        "completion_observations": timed,
                        "observed_european_matches_14d": sum(row["competition"] in EUROPE for row in timed),
                        "important_absences": "NO_REVIEWED_EVIDENCE",
                        "rotation": "NO_REVIEWED_EVIDENCE",
                    }
                game_info = payload.get("gameInfo") or {}
                live_team_context = manifest.get("team_context_discovery", {}).get(event_id)
                observations = {**observed, "workload": side_load, "summary_source": source,
                                "fresh_team_context": live_team_context,
                                "provider_weather_observed": bool(game_info.get("weather")),
                                "confirmed_lineup_required": False, "individual_international_break_required": False,
                                "recent_schedule_issue": workload_issue}
                quotes, observations["odds_source_attempts"] = market_quote_chain(
                    match.get("odds") or event.get("odds"), board_source, payload, source, kickoff.isoformat(),
                    as_of=now, target_books=PRICE_BOOK_TARGET)
                extra_quotes, attempts = fixture_quotes(price_feeds, identity, now.isoformat())
                quotes.extend(extra_quotes)
                observations["odds_source_attempts"].extend(attempts)
                reviews = accepted_reviews.get((league, event_id), {})
                daily.append(daily_analysis(identity, short, domestic, now, venue_recomputed=consistent,
                                            by_team=domestic_teams, observations=observations, quotes=quotes,
                                            board_evidence=board_source, component_model=component_model,
                                            strength=strength or archived_score_window, workload=(*home[2], *away[2]) if home[2] and away[2] else None,
                                            weather=(weather or {}).get(event_id),
                                            cup_evidence=(cup_sources or {}).get(league),
                                            ingestion_review=reviews.get("ingestion"),
                                            context_review=reviewed_context(reviews.get("context", APPROVED_CONTEXT_REVIEWS.get((league, event_id))),
                                                                            identity, side_load, now, load_reviewed_source),
                                            component_review=reviews.get("components"), verified_results=verified_results,
                                            form_pilot=form_pilot, de2_form_results=de2_form_results,
                                            calendar_intake=calendar_intake if calendar_intake and
                                            calendar_intake.unique_provider_event(identity, events.values()) else None))
            if kickoff - LIVE_WINDOW > min(captured, board_at):
                continue
            if short is None:
                skipped.append({"event_id": event_id, "league": league, "teams": fixture["teams"],
                                "missing_venue5": [s for s, feature in zip(("home", "away"), teams_features, strict=True)
                                                   if feature[0] is None], "reason": "VENUE5_HISTORY_INCOMPLETE"})
                continue
            rows.append({"event_id": event_id, "kickoff": kickoff.isoformat(), "forecast_at": now.isoformat(),
                         "league": league, "season": season, "season_basis": season_basis, "teams": fixture["teams"], "names": players,
                         **({"official_match_url": belgian_match_hint(belgian, kickoff, players)} if league == "be.1" else {}),
                         "short": short,
                         "strength": strength,
                         "observed_context": {"home": home[2], "away": away[2],
                                              "home_minutes": home[3], "away_minutes": away[3]},
                         "source": source, "kind": "PROSPECTIVE_VENUE5_RESEARCH"})
    return rows, skipped


def bind_espn_context(context, reports, cache_root, day):
    """Attach archived data only after a unique league, kickoff and home-away match."""
    archive = HistoryArchive(cache_root, 0)
    for league, official in context.items():
        registered = reports.get(league)
        if not official or not registered:
            continue
        competition = ESPN_LEAGUES[league]
        board = registered["board"]
        expected = f"{ESPN}/{competition}/scoreboard?dates={day:%Y%m%d}"
        raw, captured = archive._load(board, expected)
        valid = {event_id: (kickoff, sides) for event_id, kickoff, sides in
                 prematch_fixtures(raw, captured, day, competition, dt.timedelta(hours=48))}
        records = {row["event_id"]: row for row in registered["records"]}
        items = json.loads(raw)["events"]
        for fixture in official:
            if not fixture["competition_verified"]:
                continue
            candidates = []
            for item in items:
                event_id = item["id"]
                if event_id not in records or event_id not in valid:
                    continue
                kickoff, sides = valid[event_id]
                (event,) = item["competitions"]
                names = {team["homeAway"]: team["team"]["displayName"] for team in event["competitors"]}
                if kickoff == utc(fixture["kickoff_at"]) and names == fixture["names"]:
                    candidates.append((event_id, kickoff, sides, event))
            if len(candidates) != 1:
                continue
            event_id, kickoff, sides, event = candidates[0]
            evidence = records[event_id]["source"]
            url = f"{ESPN}/{competition}/summary?event={event_id}"
            raw_summary, stamp = archive._load(evidence, url)
            fields = summary(raw_summary, stamp, event_id, kickoff, sides)
            fixture["espn_event_id"] = event_id
            fixture["espn_identity_evidence"] = board
            fixture["lineup_evidence"] = ({"source": evidence, "scope": "PREGAME_ROSTER_PAYLOAD"}
                                          if fields["roster_payload_observed"] else None)
            fixture["odds_evidence"] = market_quotes(event.get("odds"), board, kickoff.isoformat()) or None



def alternate_context(manifest, cache_root):
    root = cache_root / "alternate-calendars"
    day = dt.date.fromisoformat(manifest["day"])
    context, issues = {}, {}
    for league, evidence in manifest.get("alternate_calendar_evidence", {}).items():
        try:
            expected = ALTERNATE_CALENDARS[league][0]
            if evidence["url"] != expected or evidence["final_url"] != expected:
                raise ValueError("Unexpected alternate calendar URL")
            checked(expected)
            context[league] = calendar_fixtures(league, read_evidence(root, evidence), evidence, day)
        except (OSError, KeyError, ValueError) as exc:
            issues[league] = str(exc)
    if manifest.get("pfl_prematch_issue"):
        issues["pfl"] = manifest["pfl_prematch_issue"]
    for fixture in manifest.get("pfl_prematch_matches", []):
        try:
            from run_ex_pfl_discovery import context_fixture, match_plan, roster_context
            league_id = fixture["official_league_id"]
            source = fixture["calendar_evidence"]
            url = source["final_url"]
            query = f"https://pfl.az/api/v1/tours/get-games?league_id={league_id}"
            page = url.removeprefix(query + "&page=") if url != query else "1"
            if (not page.isascii() or not page.isdigit() or not 1 <= int(page) <= 40
                    or (url != query and url != query + f"&page={page}")):
                raise ValueError("Unrecognized PFL calendar page")
            board = cache_root / "pfl-pregame" / f"league-{league_id}-page-{page}"
            observed = match_plan(json.loads(read_evidence(board, source)), league_id, source)
            match = next((row for row in observed if row["official_match_id"] == fixture["official_match_id"]), None)
            at = utc(fixture["kickoff_at"])
            if (not match or any(match[key] != fixture[key] for key in match)
                    or fixture["status"] != 0 or at.date() != day or utc(source["captured_at"]) >= at):
                raise ValueError("PFL fixture does not match archived board or kickoff")
            verified = context_fixture(match)
            if fixture.get("roster_observation"):
                meta = fixture["roster_observation"]["source"]
                if meta["url"] != verified["official_match_url"] or meta["final_url"] != meta["url"]:
                    raise ValueError("Unrecognized PFL squad evidence URL")
                raw = read_evidence(cache_root / "pfl-pregame" / f'detail-{match["official_match_id"]}', meta)
                verified["roster_observation"] = roster_context(match, json.loads(raw)["data"], meta)
            context.setdefault("az.1", []).append(verified)
        except (OSError, KeyError, TypeError, ValueError) as exc:
            issues["pfl"] = str(exc)
    try:
        bind_espn_context(context, manifest.get("reports", {}), cache_root, day)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        issues["espn_crosswalk"] = str(exc)
    return context, issues


OFFICIAL_RESULT_HOSTS = {**{league: {"www.uefa.com"} for league in UEFA_NEW_CUPS},
    "de.1": {"www.bundesliga.com", "www.dfb.de"}, "de.2": {"www.bundesliga.com", "www.dfb.de"},
    "en.1": {"www.premierleague.com", "fantasy.premierleague.com"}, "en.2": {"www.efl.com"},
    "es.1": {"www.laliga.com"}, "it.1": {"www.legaseriea.it", "en.legaseriea.it"}, "fr.1": {"ligue1.com", "www.ligue1.com", "www.om.fr"},
    "nl.1": {"eredivisie.nl", "www.eredivisie.nl", "www.knvb.nl"},
    "nl.2": {"keukenkampioendivisie.nl", "www.keukenkampioendivisie.nl", "www.knvb.nl"}, "pt.1": {"www.ligaportugal.pt", "ligaportugal.pt"},
    "be.1": {"www.proleague.be", "proleague.be"}, "tr.1": {"www.tff.org", "tff.org"},
    "no.1": {"www.eliteserien.no", "eliteserien.no"}, "at.1": {"www.bundesliga.at", "bundesliga.at"},
    "gr.1": {"www.slgr.gr", "slgr.gr"}, "UCL": {"www.uefa.com"}, "cz.1": {"www.chanceliga.cz"}, "sk.1": {"www.nikeliga.sk"},
    "ua.1": {"upl.ua", "www.upl.ua"}, "az.1": {"pfl.az", "www.pfl.az"},
}


def read_forecast_pack(receipt):
    metadata = json.loads(receipt.read_text())
    if artifact_base_name(metadata.get("name")) != "ex-prospective-forecasts":
        raise ValueError("Unexpected artifact receipt")
    paths = [path for path in (receipt.parent / "forecasts.jsonl",
                               receipt.parent / "forecasts/forecasts.jsonl") if path.is_file()]
    if len(paths) != 1:
        raise ValueError("Exactly one forecast ledger is required in the artifact")
    raw = paths[0].read_bytes()
    return utc(metadata["created_at"]), read_rows(raw) if raw.strip() else []


def combine_forecasts(packs):
    chosen = {}
    for sealed_at, rows in sorted(packs, key=lambda pack: pack[0]):
        for source in rows:
            row = {**source, "sealed_at": sealed_at.isoformat()}
            event = row["event_id"]
            if not utc(row["forecast_at"]) <= sealed_at < utc(row["kickoff"]):
                raise ValueError("Forecast artifact was not sealed before kickoff")
            older = chosen.get(event)
            if older and (older["league"], older["teams"], utc(older["kickoff"])) != (
                    row["league"], row["teams"], utc(row["kickoff"])):
                raise ValueError("Fixture identity changed across forecast artifacts")
            if older and older["sealed_at"] == row["sealed_at"] and older != row:
                raise ValueError("Conflicting forecasts sealed at the same instant")
            chosen.setdefault(event, row)
    return list(chosen.values())


def archived_belgian_links(manifest, cache, cutoff):
    metadata = manifest.get("belgian_calendar")
    if not metadata:
        return {}
    raw, stamp = cache._load(metadata, BELGIUM_CALENDAR)
    if stamp >= cutoff:
        return {}
    return belgian_links(raw, stamp)


def read_tracked_fixtures(packs, forecast_ids, *, leagues=None, conflicts=None):
    """Track matches from sealed pregame boards even if summaries failed."""
    tracked = {}
    for receipt in sorted(packs.glob("*/receipt.json")):
        candidates = [receipt.parent / name for name in ("forecasts/capture.json", "capture.json")]
        manifest_file = next((path for path in candidates if path.is_file()), None)
        if manifest_file is None:
            continue
        sealed = utc(json.loads(receipt.read_text())["created_at"])
        manifest = json.loads(manifest_file.read_text())
        cache = HistoryArchive(receipt.parent / "pregame-cache", 0)
        day = dt.date.fromisoformat(manifest["day"])
        belgian = archived_belgian_links(manifest, cache, sealed)
        for league, report in manifest["reports"].items():
            if leagues and league not in leagues:
                continue
            competition = ESPN_LEAGUES[league]
            url = f"{ESPN}/{competition}/scoreboard?dates={day:%Y%m%d}"
            raw, captured = cache._load(report["board"], url)
            pregame = {event: (kickoff, sides) for event, kickoff, sides in
                       prematch_fixtures(raw, captured, day, competition, dt.timedelta(hours=48))}
            for record in json.loads(raw)["events"]:
                event = record["id"]
                if event in forecast_ids or event not in pregame or (conflicts is not None and event in conflicts):
                    continue
                kickoff, sides = pregame[event]
                if not captured <= sealed < kickoff:
                    continue
                season, _ = observed_season(competition, kickoff, record.get("season", {}).get("year"))
                if type(season) is not int:
                    continue
                match, = record["competitions"]
                row = {"event_id": event, "kickoff": kickoff.isoformat(), "league": league,
                       "teams": sides, "season": season,
                       "names": {side["homeAway"]: side["team"]["displayName"] for side in match["competitors"]},
                       "forecast_at": captured.isoformat(), "sealed_at": sealed.isoformat(),
                       "kind": "PREMATCH_TRACKED_FIXTURE"}
                if league == "be.1":
                    row["official_match_url"] = belgian_match_hint(belgian, kickoff, row["names"])
                old = tracked.get(event)
                if old and any(row[field] != old[field] for field in ("kickoff", "league", "teams", "season")):
                    if conflicts is None:
                        raise ValueError("Tracked fixture identity changed across archived packs")
                    conflicts[event] = {"event_id": event, "reason": "ARCHIVED_FIXTURE_IDENTITY_CONFLICT",
                                        "observations": [{k: item[k] for k in ("league", "teams", "kickoff", "season", "sealed_at")}
                                                         for item in (old, row)]}
                    tracked.pop(event)
                    continue
                tracked.setdefault(event, row)
    return list(tracked.values())


def settle(forecasts, archive, sealed_at, official, *, expected_kind="PROSPECTIVE_VENUE5_RESEARCH"):
    officer = {}
    for row in official:
        key = row["league"], row["date"], row["home"], row["away"]
        if key in officer:
            raise ValueError("Duplicate official fixture review")
        officer[key] = row
    corroborated, provisional, pending = [], [], []
    for row in forecasts:
        event_id, kickoff = row["event_id"], utc(row["kickoff"])
        sealed = sealed_at if sealed_at is not None else utc(row["sealed_at"])
        if row["kind"] != expected_kind or not utc(row["forecast_at"]) <= sealed < kickoff:
            raise ValueError("Forecast artifact was not sealed before kickoff")
        if archive.clock() < kickoff + dt.timedelta(minutes=90):
            pending.append({"event_id": event_id, "reason": "AWAITING_FULL_TIME"})
            continue
        competition = ESPN_LEAGUES[row["league"]]
        url = f"{ESPN}/{competition}/summary?event={event_id}"
        fixture = {"event_id": event_id, "kickoff_at": row["kickoff"], "teams": row["teams"],
                   "competition": competition, "source_season": row["season"]}

        def parse(raw, captured):
            match_detail(raw, captured, fixture)
            return settled_facts(json.loads(raw), fixture, captured.isoformat())

        try:
            facts, meta = archive.get(url, parse, reusable=lambda r: r["score"] is not None)
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            pending.append({"event_id": event_id, **source_error("settled_result", url, exc)})
            continue
        if facts["score"] is None:
            pending.append({"event_id": event_id, "reason": "AWAITING_REGULATION_RESULT"})
            continue
        outcome = {"event_id": event_id, "kickoff": row["kickoff"], "teams": row["teams"],
                   "finished": facts["finished"].isoformat(), "settled_at": meta["retrieved_at"],
                   "league": row["league"], "season": row["season"],
                   "score": facts["score"], "labels": market_labels(*facts["score"]), "source": meta}
        review = officer.get((row["league"], kickoff.date().isoformat(), row["names"]["home"], row["names"]["away"]))
        if review is None:
            provisional.append(outcome)
        elif tuple(review["score"]) != facts["score"]:
            pending.append({"event_id": event_id, "reason": "OFFICIAL_SCORE_CONFLICT", "official": review})
        elif (urlsplit(review["source"]).scheme == "https" and urlsplit(review["source"]).hostname
              and urlsplit(review["source"]).netloc in OFFICIAL_RESULT_HOSTS.get(row["league"], ())
              and utc(review["verified_at"]) >= facts["finished"] and utc(review["verified_at"]) <= archive.clock()
              and review.get("scope") == "REVIEWED_OFFICIAL_RESULT"):
            corroborated.append({**outcome, "official_review": review})
        else:
            provisional.append(outcome)
    return corroborated, provisional, pending


def archive_history(packs, facts, cutoff, *, verified_outcomes=None, conflicts=None):
    """Reuse verified final scores whose evidence was available at forecast time."""
    history = {fact["event_id"]: fact for fact in facts}
    reused = set()
    for pack in sorted(packs.glob("*/receipt.json")):
        ledgers = [pack.parent / "settlement" / name for name in
                   ("outcomes.jsonl", "tracked-verified-outcomes.jsonl")]
        if not any(path.is_file() for path in ledgers):
            continue
        store = HistoryArchive(pack.parent / "settlement-cache", 0, clock=lambda: cutoff)
        sealed = utc(json.loads(pack.read_text())["created_at"])
        if sealed >= cutoff:
            continue
        lines = (line for path in ledgers if path.is_file() for line in path.read_text().splitlines())
        for line in lines:
            row = json.loads(line)
            event_id = row["event_id"]
            if conflicts is not None and event_id in conflicts:
                continue
            try:
                competition = ESPN_LEAGUES[row["league"]]
                review = row["official_review"]
                meta = row["source"]
                source = urlsplit(review["source"])
                evidence_times = [utc(item["retrieved_at"]) for item in review.get("evidence", [])]
                if max(utc(review["verified_at"]), utc(meta["retrieved_at"]), *evidence_times) > sealed:
                    raise ValueError("Archived result evidence postdates the receipt")
                available_at = sealed
                if (source.scheme != "https" or source.netloc not in OFFICIAL_RESULT_HOSTS.get(row["league"], ())
                        or review["scope"] != "REVIEWED_OFFICIAL_RESULT"
                        or review["league"] != row["league"] or review["score"] != row["score"]):
                    raise ValueError("Unverified official settlement evidence")
                event = row["event_id"]
                fixture = {"event_id": event, "kickoff_at": row["kickoff"], "teams": row["teams"],
                           "competition": competition, "source_season": row["season"]}
                for evidence in review.get("evidence", []):
                    store._load(evidence, evidence["url"])
                raw, captured = store._load(meta, f"{ESPN}/{competition}/summary?event={event}")
                detail = match_detail(raw, captured, fixture)
                fact = settled_facts(json.loads(raw), fixture, captured.isoformat())
                if (fact["score"] != tuple(row["score"]) or not fact["finished"]
                        or fact["finished"] > utc(review["verified_at"])):
                    raise ValueError("Archived settlement disagrees with source")
                if row["labels"] != market_labels(*fact["score"]):
                    raise ValueError("Archived settlement labels disagree with source")
                existing = history.get(event)
                if existing and (any(existing[key] != fact[key] for key in ("kickoff", "teams", "competition"))
                                 or (existing["score"] is not None and existing["score"] != fact["score"])):
                    raise ValueError("Conflicting archived result")
                if verified_outcomes is not None:
                    old = verified_outcomes.get(event)
                    if old is None or available_at < old[0]:
                        verified_outcomes[event] = (available_at, row, store)
                if not existing or existing["score"] is None or existing["captured_at"] > available_at:
                    history[event] = {**fact, "captured_at": available_at,
                                      "minutes": validated_team_minutes(detail, fact["teams"].values()),
                                      "source_sha256": meta["sha256"]}
                    reused.add(event)
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                if conflicts is None:
                    raise
                conflicts.add(event_id)
                history.pop(event_id, None)
                if verified_outcomes is not None:
                    verified_outcomes.pop(event_id, None)
                reused.discard(event_id)
    return list(history.values()), len(reused)


def component_audit(rows):
    counts = {market: dict.fromkeys(WEIGHTS, 0) for market in MARKETS}
    samples = {market: [] for market in MARKETS}
    for row in rows:
        for market in MARKETS:
            evidence = row.get("components", {}).get(market, {})
            assessed = weighted_evidence(evidence, as_of=row["forecast_at"])
            for component in WEIGHTS:
                counts[market][component] += component in assessed.get("contributions", {})
            if assessed["status"] == "EVIDENCE_COMPLETE_UNCALIBRATED":
                samples[market].append((utc(row["kickoff"]).date(), row["short"][market], row["labels"][market],
                                        tuple(assessed["contributions"][key] for key in WEIGHTS)))
    estimates = {market: compare_calibration(sorted(samples[market])) for market in MARKETS}
    return {"component_coverage": counts, "complete_weighted_rows": {k: len(v) for k, v in samples.items()},
            "chronological_component_research": estimates, "production_allowed": False}


def select_evaluation_rows(model, rows, design=None):
    """Choose the frozen model's cohort from a settlement ledger that spans dates."""
    boundary = max(utc(model["original_last_kickoff"]), utc(model["frozen_at"]))
    original = set(model["original_ids"])
    start = utc(design["holdout_start"]) if design else boundary
    end = utc(design["holdout_end"]) if design else None
    if design and not utc(design["registered_at"]) <= start < end:
        raise ValueError("Invalid preregistered test window")
    return [row for row in rows if row["event_id"] not in original
            and utc(row["forecast_at"]) >= max(boundary, start)
            and utc(row["kickoff"]) > boundary
            and (end is None or utc(row["kickoff"]) < end)]



def main():
    if sys.argv[1:2] == ["daily-v1"]:
        from research.performance_v1_daily import main as daily_v1

        daily_v1(sys.argv[2:])
        return
    if sys.argv[1:2] == ["settle-v1"]:
        from research.performance_v1_settlement import main as settle_v1

        settle_v1(sys.argv[2:])
        return
    if sys.argv[1:2] in (["review-sealed-research"], ["two-day-research"]):
        from research.prematch_evidence_review import main as review_main

        review_main(sys.argv[2:])
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--official-calendar-package", type=Path, action="append", default=[])
    parser.add_argument("--daily-capture")
    parser.add_argument("--de2-form-pilot", type=Path)
    parser.add_argument("--league", choices=APPROVED_LEAGUES, action="append")
    parser.add_argument("--export-v1-research-inputs", action="store_true")
    parser.add_argument("--frozen-v1-research", action="store_true")
    parser.add_argument("--component-research", action="store_true")
    parser.add_argument("--pup", action="store_true", help="Run explicit post-analysis PUP checks")
    parser.add_argument("--prior-pregame", type=Path)
    parser.add_argument("--prior-form-reviews", type=Path)
    parser.add_argument("--component-archive", type=Path)
    parser.add_argument("--domestic-packs", type=Path)
    parser.add_argument("--cup-form-package", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--historical-facts", type=Path)
    parser.add_argument("--export-facts", type=Path)
    parser.add_argument("--prior-settlements", type=Path)
    parser.add_argument("--weekly-scoreboards", type=Path)
    parser.add_argument("--forecast-ledger", type=Path)
    parser.add_argument("--sealed-at")
    parser.add_argument("--packs", type=Path, help="Directory containing individually verified GitHub artifact receipts")
    parser.add_argument("--official", type=Path)
    parser.add_argument("--auto-official", action="store_true")
    parser.add_argument("--frozen-model", type=Path)
    parser.add_argument("--design", type=Path)
    args = parser.parse_args()
    current = dt.datetime.now(dt.timezone.utc)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.daily_capture:
        from run_ex_prematch_archive import collect_registered, seed_recent_pregame

        day = dt.date.fromisoformat(args.daily_capture)
        if not (current - dt.timedelta(days=1)).date() <= day <= (current + RESEARCH_WINDOW).date():
            parser.error("Choose an upcoming UTC date within the 96-hour research horizon")
        args.capture = args.output_dir / "capture.json"
        leagues = tuple(dict.fromkeys(args.league or APPROVED_LEAGUES))
        daily_archive = HistoryArchive(args.cache, 26 * len(leagues), fetch=paced_download(.75))
        if args.prior_pregame:
            seed_recent_pregame(args.prior_pregame, daily_archive, day)
        live = collect_registered(daily_archive, day, 25, leagues, horizon=RESEARCH_WINDOW)
        live["research_window_hours"] = 96
        live["cache_hits"] = daily_archive.cache_hits
        if live["reports"].get("be.1", {}).get("eligible"):
            calendar_cache = HistoryArchive(args.cache, 1, fetch=paced_download(.75))
            try:
                _, live["belgian_calendar"] = calendar_cache.get(
                    BELGIUM_CALENDAR, belgian_links, max_age=dt.timedelta(hours=6))
            except (OSError, ValueError, TypeError, KeyError) as exc:
                live["errors"].append({"league": "be.1", **source_error("official_fixture_links", BELGIUM_CALENDAR, exc)})
        live["price_feeds"] = reuse_price_captures(args.cache, args.output_dir, day, daily_archive.clock())
        live["price_feeds"].extend(capture_price_feeds(args.output_dir, day, live["reports"]))
        initial_feeds = load_price_feeds(args.output_dir, live["price_feeds"])
        pending_prices = missing_live_prices(live, daily_archive, initial_feeds, daily_archive.clock())
        live["price_feeds"].extend(capture_backup_prices(args.output_dir, pending_prices))
        remember_price_captures(args.cache, args.output_dir, day, live["price_feeds"])
        team_budget = 2 * sum(len(report["records"]) for report in live["reports"].values())
        live["team_context_discovery"] = collect_live_team_context(
            HistoryArchive(args.cache, team_budget, fetch=paced_download(.15)), live)
        atomic_write(args.capture, json.dumps(live).encode())
    if args.capture:
        if args.forecast_ledger or (not args.historical_facts and (not args.plan or not args.history)):
            parser.error("Capture mode requires archived facts or raw history and its plan")
        if args.historical_facts:
            facts, missing = portable_facts(args.historical_facts), 0
        else:
            facts, missing = load_facts(json.loads(args.plan.read_text()), args.history)
        if not facts or missing:
            raise ValueError("Incomplete historical archive")
        if args.export_facts and not args.historical_facts:
            payload = [dict(row, **{field: row[field].isoformat() if row[field] is not None else None
                                   for field in ("kickoff", "captured_at", "finished")}) for row in facts]
            atomic_write(args.export_facts, jsonl(payload))
        manifest = json.loads(args.capture.read_text())
        if args.league:
            manifest["reports"] = {key: value for key, value in manifest["reports"].items()
                                   if key in args.league}
        archive = HistoryArchive(args.cache, 0)
        model, weather, weather_errors = None, {}, {}
        if args.component_research:
            from ex_history_environment import coordinates
            from ex_pregame_weather import forecast

            registry = json.loads(Path("config/ex_history_venues.json").read_text())
            registry.update(json.loads(Path("config/ex_pregame_venues.json").read_text()))
            weather_archive = HistoryArchive(args.cache, 25 * len(manifest["reports"]), fetch=paced_download(.75))
            for league, report in manifest["reports"].items():
                for record in report["records"]:
                    event = record["event_id"]
                    try:
                        url = f"{ESPN}/{ESPN_LEAGUES[league]}/summary?event={event}"
                        raw, stamp = archive._load(record["source"], url)
                        kickoff = utc(record["kickoff_at"])
                        summary(raw, stamp, event, kickoff, record["teams"])
                        venue = (json.loads(raw).get("gameInfo") or {}).get("venue")
                        point = coordinates(venue, registry)
                        if point is None:
                            weather_errors[event] = {"category": "VENUE_COORDINATES_UNVERIFIED"}
                            continue
                        item = forecast(weather_archive, point, kickoff.isoformat(),
                                        lambda: archive.clock().isoformat())
                        weather[event] = {**item, "venue_source": registry[str(venue["id"])]["source"]}
                    except (OSError, ValueError, TypeError, KeyError, AttributeError, BudgetExhausted) as exc:
                        weather_errors[event] = source_error("research_weather", None, exc)
        cup_sources, cup_source_errors = {}, {}
        official_cups = HistoryArchive(args.cache, 2 * len(UEFA_NEW_CUPS), fetch=paced_download(.75))
        for league in UEFA_NEW_CUPS:
            records = manifest["reports"].get(league, {}).get("records") or []
            if not records:
                continue
            evidence, errors = cup_fixture_chain(official_cups, league, manifest["day"], len(records))
            if evidence:
                cup_sources[league] = evidence
            if errors:
                cup_source_errors[league] = errors
        plan = reviewed_schedule_plan(dt.date.fromisoformat(manifest["day"]), archive.clock())
        team_history, team_sources, team_history_errors = collect_cup_history(
            HistoryArchive(args.cache, 2 * len(plan), fetch=paced_download(.75)), manifest)
        # Establish the cutoff after all source acquisition and integrity verification.
        cutoff = archive.clock()
        reused = 0
        verified_results = {}
        history_conflicts = set()
        if args.prior_settlements:
            facts, reused = archive_history(args.prior_settlements, facts, cutoff, conflicts=history_conflicts, verified_outcomes=verified_results)
        daily = []
        domestic = None
        supplemental = []
        if args.domestic_packs:
            receipts = sorted(args.domestic_packs.glob("*/receipt.json"), key=lambda path: int(path.parent.name))
            candidates = [path for path in receipts if utc(json.loads(path.read_text())["created_at"]) < cutoff]
            if candidates:
                pack = candidates[-1].parent
                domestic = domestic_snapshot(pack)
                domestic_leagues = tuple(league for league in APPROVED_LEAGUES if league not in UEFA_CUPS)
                if any(manifest["reports"].get(key, {}).get("records") for key in UEFA_NEW_CUPS):
                    supplemental = archived_domestic_boards(pack, cutoff, (*domestic_leagues, *CUP_HISTORY_SLUGS))
                else:
                    supplemental = archived_domestic_boards(pack, cutoff)
        rolling = []
        if args.weekly_scoreboards or supplemental or team_history:
            existing = {r["event_id"]: r for r in facts}
            weekly = scoreboard_facts(args.weekly_scoreboards, cutoff, conflicts=history_conflicts) if args.weekly_scoreboards else []
            for row in weekly + supplemental + team_history:
                event = row["event_id"]
                prior = existing.get(event)
                if prior and (any(prior[key] != row[key] for key in ("teams", "competition", "kickoff"))
                              or (prior["score"] is not None and prior["score"] != row["score"])):
                    history_conflicts.add(event)
                elif prior is None or prior["score"] is None and row["score"] is not None:
                    rolling.append(row)
                    existing[event] = row
            facts = [row for event, row in existing.items() if event not in history_conflicts]
        verified_results = {event: proof for event, proof in verified_results.items() if event not in history_conflicts}
        performance = {}
        if args.component_research:
            from ex_performance_v1 import attach_daily, experiment
            from ex_research_components import archive_weather, audit

            archived_weather = archive_weather(args.component_archive, cutoff) if args.component_archive else {}
            model = audit(facts, as_of=cutoff, external_observations=archived_weather)
            atomic_write(args.output_dir / "component-research-audit.json",
                         (json.dumps(model, indent=2) + "\n").encode())
        from ex_official_calendar_intake import CalendarIntake, refresh_de2_calendar

        refreshed, refresh_errors = [], []
        if args.daily_capture and "de.2" in manifest["reports"] and args.official_calendar_package:
            calendars = HistoryArchive(args.cache, len(args.official_calendar_package), fetch=paced_download(.75))
            refreshed, refresh_errors = refresh_de2_calendar(
                args.official_calendar_package, manifest["reports"]["de.2"]["records"],
                calendars, args.output_dir, cutoff)
            cutoff = archive.clock()
        calendar_intake = CalendarIntake([*refreshed, *args.official_calendar_package])
        calendar_intake.errors.extend(refresh_errors)
        load_reviewed_source = batch_source_loader(archive._load)
        form_pilot = None
        if args.de2_form_pilot:
            from research.de2_form_pilot import load_accepted_pilot

            form_pilot = load_accepted_pilot(args.de2_form_pilot)
        de2_form_results, de2_form_collection = None, None
        if "de.2" in manifest["reports"]:
            from ex_de2_form_acceptance import collect_missing_form

            form_archive = HistoryArchive(args.cache, 0, fetch=paced_download(.75))
            de2_form_results, de2_form_collection = collect_missing_form(
                manifest["reports"]["de.2"]["records"], facts, form_archive, cutoff,
                live=bool(args.daily_capture), prior_pregame=args.prior_pregame,
                independent=verified_results)
            cutoff = archive.clock()
        price_feeds = load_price_feeds(args.capture.parent, manifest.get("price_feeds", []))

        forecasts, skipped = forecast_rows(manifest, archive, facts, cutoff, daily=daily, domestic=domestic,
                                           component_model=model, weather=weather, cup_sources=cup_sources,
                                           verified_results=verified_results,
                                           reviewed_source_loader=load_reviewed_source, calendar_intake=calendar_intake, form_pilot=form_pilot,
                                           de2_form_results=de2_form_results, price_feeds=price_feeds)
        admitted = {}
        previous_form_reviews = prior_form_reviews(args.prior_form_reviews)
        cup_form_report = []
        if args.export_v1_research_inputs or args.cup_form_package:
            gaps = {side["team_id"] for row in daily if row["fixture"]["league"] in UEFA_CUPS
                    for side in row["domestic_diagnostics"].values()
                    if side.get("reason") or side.get("missing_samples") or any(
                        set(events) - set(side.get("independent_results", {}).get(window, {}).get("confirmed_event_ids", []))
                        for window, events in side.get("form_sample_event_ids", {}).items())}
            extra, cup_form_report = collect_crosschecked(args.cup_form_package, manifest, cutoff, gaps)
            research_facts = {row["event_id"]: row for row in facts}
            research_conflicts = set(history_conflicts)
            for row in extra:
                key = row["event_id"]
                old = research_facts.get(key)
                if old and (any(old[k] != row[k] for k in ("kickoff", "teams", "competition"))
                            or old["score"] is not None and old["score"] != row["score"]):
                    research_conflicts.add(key)
                elif not old or old["score"] is None:
                    research_facts[key] = row
            admitted, lineage_status = review_cup_pairs(args.cup_form_package,
                [row for row in extra if row["event_id"] not in research_conflicts],
                cutoff, cup_form_report, APPROVED_FORM_LINEAGES, APPROVED_FORM_OBSERVATIONS, previous_form_reviews)
            if admitted:
                for key, entry in admitted.items():
                    verified_results.setdefault(key, entry)
                accepted_facts = {row["event_id"]: row for row in facts}
                for event in admitted:
                    accepted_facts[event] = {**research_facts[event], "reviewed_cup_form": True}
                facts = list(accepted_facts.values())
                daily.clear()
                forecasts, skipped = forecast_rows(manifest, archive, facts, cutoff, daily=daily, domestic=domestic,
                    component_model=model, weather=weather, cup_sources=cup_sources, verified_results=verified_results,
                    reviewed_source_loader=load_reviewed_source, calendar_intake=calendar_intake, form_pilot=form_pilot,
                    de2_form_results=de2_form_results, price_feeds=price_feeds)
            atomic_write(args.output_dir / "cup-form-crosscheck.json", (json.dumps({
                "independent_events": len(admitted), "lineage_status": lineage_status,
                "gap_teams": sorted(gaps), "sources": cup_form_report,
                "new_research_events": sum(row.get("crosscheck_sha256") is not None
                                           for key, row in research_facts.items() if key not in research_conflicts),
                "conflicts": sorted(research_conflicts - history_conflicts),
            }, indent=2) + "\n").encode())
            atomic_write(args.output_dir / "v1-research-inputs.jsonl", jsonl([
                {**row, **{field: row[field].isoformat() if row[field] is not None else None
                          for field in ("kickoff", "captured_at", "finished")}}
                for key, row in research_facts.items() if key not in research_conflicts
                and row["score"] is not None and row["finished"]
                and row["finished"] < cutoff and row["captured_at"] < cutoff
            ]))
        if args.component_research:
            performance = experiment([r for r in facts if r["captured_at"] < cutoff])
            atomic_write(args.output_dir / "performance-v1-audit.json",
                         (json.dumps(performance, indent=2) + "\n").encode())
            attach_daily(daily, facts, cutoff, performance)
        elif args.frozen_v1_research:
            from ex_performance_v1 import attach_daily
            from research.performance_v1_approval import SETTINGS

            attach_daily(daily, facts, cutoff, {"settings": SETTINGS})
        publication_check = archive.clock()
        elapsed = {row["fixture"]["event_id"] for row in daily
                   if publication_check >= utc(row["fixture"]["kickoff_at"])}
        if elapsed:
            skipped.extend({"event_id": event, "reason": "PUBLICATION_AFTER_KICKOFF"} for event in sorted(elapsed))
            daily = [row for row in daily if row["fixture"]["event_id"] not in elapsed]
            forecasts = [row for row in forecasts if row["event_id"] not in elapsed]
        evidence_batch = form_evidence_batch(daily, facts, cutoff, load_reviewed_source,
                                             previous_reviews=previous_form_reviews,
                                             de2_form_results=de2_form_results, cup_form_results=admitted)
        if de2_form_collection is not None:
            evidence_batch["de2_form_collection"] = de2_form_collection
        evidence_batch["reviewed_source_failures"] = list(load_reviewed_source.failures.values())
        atomic_write(args.output_dir / "form-evidence-batch.json",
                     (json.dumps(evidence_batch, ensure_ascii=False, indent=2) + "\n").encode())

        from ex_daily_selection import daily_selection, verified_fixture_ids

        horizon = RESEARCH_WINDOW if manifest.get("research_window_hours") == 96 else LIVE_WINDOW
        selection = daily_selection(daily, verified_fixture_ids(manifest, archive, publication_check, horizon=horizon),
                                    pup_requested=args.pup)
        atomic_write(args.output_dir / "daily-selection.json",
                     (json.dumps(selection, ensure_ascii=False, indent=2) + "\n").encode())
        atomic_write(args.output_dir / "calendar-intake.json", (json.dumps(calendar_intake.report(), indent=2) + "\n").encode())
        atomic_write(args.output_dir / "daily-analysis.json", (json.dumps(daily, indent=2) + "\n").encode())
        atomic_write(args.output_dir / "forecasts.jsonl", jsonl(forecasts))
        context, issues = alternate_context(manifest, args.cache)
        atomic_write(args.output_dir / "official-fixture-context.json",
                     (json.dumps(context, ensure_ascii=False, indent=2) + "\n").encode())
        history_gaps, paired_model_gaps = [], []
        for row in daily:
            if row.get("performance_v1"):
                continue
            fixture = row["fixture"]
            sides = {}
            for side, detail in row["domestic_diagnostics"].items():
                club = detail["team_id"]
                attempts = [error for error in team_history_errors
                            if error.get("club") == club or f"/teams/{club}/" in (error.get("url") or "")]
                sides[side] = {**detail, "team": fixture[side], "source_errors": attempts,
                               "schedule_source_state": "CONFIGURED" if club in plan else "NO_REVIEWED_BINDING"}
            gap = {"fixture": fixture, "teams": sides}
            paired_model_gaps.append(gap)
            if not (row["domestic_research"] or {}).get("baseline") and row["venue5_research"] is None:
                history_gaps.append(gap)
        report = {"forecasts": len(forecasts), "historical_matches": len(facts),
                  "supplemental_scoreboard_records": len(supplemental),
                  "reused_verified_outcomes": reused, "rolling_scoreboard_matches": len(rolling), "skipped": skipped,
                  "daily_fixture_records": len(daily), "historical_sample_gaps": history_gaps,
                  "paired_model_gaps": paired_model_gaps,
                  "archived_independent_results": len(verified_results),
                  "form_evidence_batch": {key: value for key, value in evidence_batch.items() if key not in {"events", "context_gaps_by_fixture"}},
                  "fixtures_with_independent_performance_samples": sum(any(
                      group["confirmed_event_ids"]
                      for side in row["domestic_diagnostics"].values()
                      for group in side.get("independent_results", {}).values()) for row in daily),
                  "fixtures_with_timed_workload_both_sides": sum(all(
                      value["completion_observations"]
                      for value in row["observed_inputs"]["workload"].values()) for row in daily),
                  "domestic_source_coverage": domestic[1] if domestic else [],
                  "domestic_baselines": sum(bool((row["domestic_research"] or {}).get("baseline")) for row in daily),
                  "daily_research_covered": sum(row["venue5_research"] is not None or
                                                bool((row["domestic_research"] or {}).get("baseline")) or
                                                any(p["components"]["team_strength"]["score"] is not None
                                                    for p in row["component_research"].values()) for row in daily),
                  "final_markets": sum(len(row["final_markets"]) for row in daily),
                  "market_blockers": dict(Counter(
                      issue for row in daily for result in row["auto_control_by_market"].values()
                      for issue in result["issues"])),
                  "historical_events_quarantined": sorted(history_conflicts),
                  "weather_sources_observed": len(weather), "weather_errors": weather_errors,
                  "capture_source_errors": manifest.get("errors", []),
                  "cup_source_errors": cup_source_errors,
                  "live_team_context_discovery": manifest.get("team_context_discovery", {}),
                  "cup_team_history_sources": team_sources, "cup_team_history_errors": team_history_errors,
                  "capture_cache_hits": manifest.get("cache_hits", 0),
                  "capture_network_requests": manifest.get("requests"),
                  "alternate_fixtures": {league: len(rows) for league, rows in context.items()},
                  "alternate_calendar_issues": issues}
    else:
        if args.packs:
            if args.forecast_ledger or args.sealed_at:
                parser.error("Use packs or a single forecast ledger")
            packs = [read_forecast_pack(receipt) for receipt in sorted(args.packs.glob("*/receipt.json"))]
            if not packs:
                raise ValueError("No forecast artifact receipts")
            if args.league:
                packs = [(at, [row for row in rows if row["league"] in args.league])
                         for at, rows in packs]
            forecasts, sealed = combine_forecasts(packs), None
        else:
            if not args.forecast_ledger or not args.sealed_at:
                parser.error("Settlement mode requires a forecast ledger and artifact creation time")
            raw = args.forecast_ledger.read_bytes()
            forecasts, sealed = (read_rows(raw) if raw.strip() else []), utc(args.sealed_at)
        tracking_conflicts = {}
        tracked = read_tracked_fixtures(args.packs, {r["event_id"] for r in forecasts},
                                       leagues=args.league, conflicts=tracking_conflicts) if args.packs else []
        if args.league:
            forecasts = [row for row in forecasts if row["league"] in args.league]
            tracked = [row for row in tracked if row["league"] in args.league]
        verified_archive, settlement_conflicts = {}, set()
        if args.prior_settlements:
            archive_history(args.prior_settlements, [], current, verified_outcomes=verified_archive,
                            conflicts=settlement_conflicts)

        def reuse(matches):
            old, queued, quarantined = [], [], []
            for fixture in matches:
                event = fixture["event_id"]
                if event in settlement_conflicts:
                    quarantined.append({"event_id": event, "reason": "ARCHIVED_RESULT_CONFLICT"})
                    continue
                entry = verified_archive.get(event)
                if entry is None:
                    queued.append(fixture)
                    continue
                _, row, store = entry
                if (row["league"] != fixture["league"] or row["teams"] != fixture["teams"]
                        or utc(row["kickoff"]) != utc(fixture["kickoff"])):
                    quarantined.append({"event_id": event, "reason": "ARCHIVED_RESULT_IDENTITY_MISMATCH"})
                    continue
                for meta in [row["source"], *row["official_review"].get("evidence", [])]:
                    raw, _ = store._load(meta, meta["url"])
                    atomic_write(args.cache / "raw" / meta["sha256"], raw)
                old.append(row)
            return queued, old, quarantined

        queued_forecasts, prior_forecasts, quarantined_forecasts = reuse(forecasts)
        queued_tracked, prior_tracked, quarantined_tracked = reuse(tracked)
        official = json.loads(args.official.read_text()) if args.official else []
        # Official sources and primary score results have separate request budgets.
        fetch = paced_download(.75)
        result_archive = HistoryArchive(args.cache, len(queued_forecasts) + len(queued_tracked), fetch=fetch)
        official_errors = []
        if args.auto_official:
            official_archive = HistoryArchive(args.cache, 32, fetch=fetch)
            found, official_errors = league_reviews(queued_forecasts + queued_tracked, official_archive)
            known = {(r["league"], r["date"], r["home"], r["away"]) for r in official}
            official.extend(r for r in found if (r["league"], r["date"], r["home"], r["away"]) not in known)
        corroborated, provisional, pending = settle(
            queued_forecasts, result_archive,
            sealed, official,
        )
        verified_tracking, provisional_tracking, pending_tracking = settle(
            queued_tracked, result_archive, None, official, expected_kind="PREMATCH_TRACKED_FIXTURE",
        )
        corroborated = prior_forecasts + corroborated
        verified_tracking = prior_tracked + verified_tracking
        atomic_write(args.output_dir / "tracked-verified-outcomes.jsonl", jsonl(verified_tracking))
        atomic_write(args.output_dir / "tracked-provisional-outcomes.jsonl", jsonl(provisional_tracking))
        atomic_write(args.output_dir / "outcomes.jsonl", jsonl(corroborated))
        atomic_write(args.output_dir / "provisional-outcomes.jsonl", jsonl(provisional))
        rows = join_holdout(forecasts, corroborated) if corroborated else []
        model = json.loads(args.frozen_model.read_text()) if args.frozen_model else None
        design = json.loads(args.design.read_text()) if args.design else None
        cohort = select_evaluation_rows(model, rows, design) if model else []
        report = {"corroborated": len(rows), "provisional": len(provisional), "pending": pending + quarantined_forecasts,
                  "official_source_errors": official_errors,
                  "verified_outcomes_reused": len(prior_forecasts) + len(prior_tracked),
                  "new_primary_requests": result_archive.requests,
                  "fixture_result_tracking": {"verified": len(verified_tracking),
                                              "provisional": len(provisional_tracking),
                                              "pending": pending_tracking + quarantined_tracked + list(tracking_conflicts.values()),
                                              "fixture_identity_conflicts": len(tracking_conflicts)},
                  "eligible_evaluation_rows": len(cohort),
                  "components": component_audit(rows),
                  "evaluation": evaluate(model, cohort, design, evaluation_at=current) if cohort else {"status": "NO_ELIGIBLE_HOLDOUT"}}
        if args.packs:
            from ex_performance_v1 import settled_daily_pairs

            report["performance_v1"] = settled_daily_pairs(args.packs, corroborated + verified_tracking)
            from ex_production_calibration_samples import sample_progress, settled_production_samples

            production_samples = settled_production_samples(args.packs, corroborated + verified_tracking, current)
            atomic_write(args.output_dir / "production-calibration-samples.jsonl", jsonl(production_samples))
            report["production_calibration_progress"] = sample_progress(production_samples, current)
            report["production_calibration_by_league"] = {
                league: sample_progress([row for row in production_samples
                                         if row["competition"] == league], current)
                for league in (args.league or APPROVED_LEAGUES)
            }
    has_final = report.get("final_markets", 0) > 0
    report.update({"generated_at": current.isoformat(), "production_allowed": has_final,
                   "ex_final_allowed": has_final})
    atomic_write(args.output_dir / "report.json", (json.dumps(report, indent=2) + "\n").encode())
    print(json.dumps(report))


if __name__ == "__main__":
    main()
