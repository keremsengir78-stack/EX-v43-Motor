"""The Odds API event quotes. Credentials are used for transport only."""
from datetime import datetime, timezone
import hashlib
import json
import os
import re
from urllib.parse import urlencode
from urllib.request import urlopen

from ex_cross_verify import norm
from ex_history_archive import atomic_write, utc

ROOT = "https://api.the-odds-api.com/v4/sports"
SPORTS = {"UCL": "soccer_uefa_champs_league", "UEL": "soccer_uefa_europa_league",
          "UECL": "soccer_uefa_europa_conference_league", "en.1": "soccer_epl",
          "de.1": "soccer_germany_bundesliga", "de.2": "soccer_germany_bundesliga2",
          "es.1": "soccer_spain_la_liga", "it.1": "soccer_italy_serie_a",
          "fr.1": "soccer_france_ligue_one", "nl.1": "soccer_netherlands_eredivisie",
          "pt.1": "soccer_portugal_primeira_liga", "be.1": "soccer_belgium_first_div",
          "tr.1": "soccer_turkey_super_league", "no.1": "soccer_norway_eliteserien"}
API_MARKETS = {"KG_VAR": ("btts",), "2.5_UST": ("totals", "alternate_totals"),
               "MS1": ("h2h",), "MS2": ("h2h",)}


def matches(payload, fixture, sport):
    return (payload.get("sport_key") == sport
            and utc(payload["commence_time"]) == utc(fixture["kickoff_at"])
            and all(norm(payload[f"{side}_team"]) == norm(fixture[side]) for side in ("home", "away")))


def rows(payload, source, fixture):
    sport = SPORTS.get(fixture["league"])
    if not sport or not matches(payload, fixture, sport) or payload["id"] != source["provider_event"]:
        return
    for book in payload["bookmakers"]:
        for market in book["markets"]:
            key = market.get("key")
            stamp = market.get("last_update")
            if not stamp:
                continue
            for outcome in market["outcomes"]:
                label = outcome.get("name")
                if key == "h2h" and label in (payload["home_team"], payload["away_team"]):
                    code, selection, line = ("MS1", "HOME", None) if label == payload["home_team"] else ("MS2", "AWAY", None)
                elif key in {"totals", "alternate_totals"} and label == "Over" and outcome.get("point") == 2.5:
                    code, selection, line = "2.5_UST", "OVER", 2.5
                elif key == "btts" and label == "Yes":
                    code, selection, line = "KG_VAR", "YES", None
                else:
                    continue
                if code in source["requested_markets"]:
                    yield {**fixture, "market": code, "selection": selection, "line": line,
                           "status": "OPEN", "period": "FULL_TIME", "bookmaker": book["title"],
                           "decimal_odds": outcome["price"], "observed_at": stamp}


def download(url, token, **params):
    # The provider requires a query parameter. Never include that URL or a
    # transport exception in the evidence manifest.
    with urlopen(url + "?" + urlencode({"apiKey": token, **params}), timeout=8) as res:
        raw = res.read(5_000_001)
    if len(raw) > 5_000_000:
        raise ValueError("Oversized odds response")
    return raw


def capture(directory, pending, *, clock=lambda: datetime.now(timezone.utc)):
    if not pending:
        return []
    token = os.getenv("EX_ODDS_API_KEY")
    boards, failures = {}, {}
    result = []
    rate_limited = False

    def save(raw, name):
        atomic_write(directory / name, raw)
        return dict(file=name, sha256=hashlib.sha256(raw).hexdigest(), retrieved_at=clock().isoformat())

    from ex_price_feeds import PRICE_WINDOW

    for fixture, missing in pending:
        event = fixture["event_id"]
        kickoff = utc(fixture["kickoff_at"])
        if not kickoff - PRICE_WINDOW <= clock() < kickoff:
            continue
        sport = SPORTS.get(fixture["league"])
        if not sport:
            continue
        url = f"{ROOT}/{sport}/events"
        base = dict(adapter="the_odds_api", source=url, league=fixture["league"],
                    kickoff_at=fixture["kickoff_at"], fixture_id=event, requested_markets=sorted(missing))
        if rate_limited:
            result.append({**base, "status": "RATE_LIMITED"})
            continue
        if not token:
            result.append({**base, "status": "CREDENTIAL_REQUIRED"})
            continue
        if sport not in boards and sport not in failures:
            try:
                raw = download(url, token)
                events = json.loads(raw)
                if not isinstance(events, list):
                    raise ValueError("Invalid events list")
                boards[sport] = events, save(raw, f"odds-api-{sport}-events.json")
            except (OSError, ValueError, TypeError) as exc:
                failures[sport] = getattr(exc, "code", None) or type(exc).__name__
                rate_limited = failures[sport] == 429
        if sport in failures:
            result.append({**base, "status": "UNAVAILABLE", "error": failures[sport]})
            continue
        events, catalogue = boards[sport]
        try:
            found = [item for item in events if matches(item, fixture, sport)]
            if len(found) != 1 or not re.fullmatch(r"[A-Za-z0-9_-]+", found[0]["id"]):
                result.append({**base, "status": "FIXTURE_NOT_UNIQUELY_MATCHED", "catalogue": catalogue})
                continue
            if clock() >= kickoff:
                continue
            provider = found[0]["id"]
            quote_url = f"{url}/{provider}/odds"
            base = {**base, "source": quote_url, "provider_event": provider, "catalogue": catalogue}
            keys = sorted({key for market in missing for key in API_MARKETS[market]})
            raw = download(quote_url, token, regions=os.getenv("EX_ODDS_API_REGIONS", "eu"),
                           markets=",".join(keys), oddsFormat="decimal", dateFormat="iso")
            result.append({**base, "status": "CAPTURED", **save(raw, f"odds-api-{event}.json")})
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            error = getattr(exc, "code", None) or type(exc).__name__
            rate_limited = error == 429
            result.append({**base, "status": "UNAVAILABLE", "error": error})
    return result
