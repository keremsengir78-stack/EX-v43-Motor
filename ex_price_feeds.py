"""Collect configured HTTPS price feeds and select an actionable pre-match quote."""

import datetime as dt
import hashlib
import json
import os
from urllib.parse import urlsplit
from urllib.request import urlopen

from ex_cross_verify import norm
from ex_fixture_odds import check_odds
from ex_history_archive import atomic_write, utc

PRICE_WINDOW = dt.timedelta(hours=72)
PRICE_BOOK_TARGET = 3

MARKET_LINES = {"2.5_UST": ("OVER", 2.5), "KG_VAR": ("YES", None),
                "MS1": ("HOME", None), "MS2": ("AWAY", None)}


def book_key(name):
    return "".join(character for character in name.casefold() if character.isalnum())


def eligible_book_quotes(quotes, market, as_of, *, starts_at=None):
    allowed = {book_key(name) for name in os.getenv("EX_PRICE_BOOKMAKERS", "").split(",")
               if name.strip()}
    latest = {}
    for quote in quotes:
        if (quote.get("market") != market
                or check_odds(quote, as_of)["status"] != "VERIFIED_INPUT"):
            continue
        observed = utc(quote["observed_at"])
        book = book_key(quote["bookmaker"])
        if (allowed and book not in allowed) or (starts_at and observed < starts_at):
            continue
        # For one bookmaker, prefer the newest quote. At the same time use the
        # lower price if distributors disagree.
        rank = (observed, -quote["decimal_odds"], quote["source"])
        if book not in latest or rank > latest[book][0]:
            latest[book] = rank, quote
    return [quote for _, quote in latest.values()]


def best_quote(quotes, market, as_of, *, starts_at=None):
    return max(eligible_book_quotes(quotes, market, as_of, starts_at=starts_at),
               key=lambda quote: (quote["decimal_odds"], utc(quote["observed_at"]),
                                  book_key(quote["bookmaker"])), default=None)


def reported_price(quotes):
    """Average up to three distinct books, prioritizing fresh observations."""
    sample = sorted(quotes, key=lambda quote: (
        -utc(quote["observed_at"]).timestamp(), book_key(quote["bookmaker"])
    ))[:PRICE_BOOK_TARGET]
    return {
        "reported_decimal_odds": sum(q["decimal_odds"] for q in sample) / len(sample) if sample else None,
        "reported_price_method": ("BOOKMAKER_MEAN" if len(sample) > 1
                                  else "SINGLE_BOOKMAKER" if sample else None),
        "reported_price_quotes": sample,
    }


def capture_price_feeds(directory, day, reports=None):
    feeds = os.getenv("EX_PRICE_FEED_URLS", "").split()
    manifest = []
    for index, template in enumerate(dict.fromkeys(feeds)):
        url = template.replace("{date}", str(day))
        parts = urlsplit(url)
        source = parts.hostname
        if parts.scheme != "https" or not source or parts.username or parts.password or parts.query:
            manifest.append({"source": source, "status": "INVALID_FEED_URL"})
            continue
        try:
            with urlopen(url, timeout=8) as response:
                if urlsplit(response.geturl()).scheme != "https":
                    raise ValueError("Expected HTTPS")
                raw = response.read(5_000_001)
            if len(raw) > 5_000_000 or not isinstance(json.loads(raw), list):
                raise ValueError("Expected bounded JSON array")
            stamp = dt.datetime.now(dt.timezone.utc).isoformat()
            path = directory / f"price-feed-{index}.json"
            atomic_write(path, raw)
            manifest.append({"source": url, "status": "CAPTURED", "retrieved_at": stamp,
                             "file": path.name, "sha256": hashlib.sha256(raw).hexdigest()})
        except (OSError, ValueError) as exc:
            manifest.append({"source": url, "status": "UNAVAILABLE",
                             "error": getattr(exc, "code", None) or type(exc).__name__})
    manifest.extend(capture_oddspedia(directory, day, reports or {}))
    return manifest


def capture_oddspedia(directory, day, reports):
    from ex_oddspedia_prices import LEAGUE_PAGES, ROOT, download, event_urls

    entries = []
    for league, path in LEAGUE_PAGES.items():
        report = reports.get(league, {})
        kicks = {utc(fixture["kickoff_at"]) for fixture in report.get("records", [])}
        if not kicks:
            continue
        board = ROOT + path
        try:
            board_raw, retrieved, observed = download(board)
            events = event_urls(board_raw, day)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            entries.append({"source": board, "status": "UNAVAILABLE",
                            "error": getattr(exc, "code", None) or type(exc).__name__})
            continue
        for event in events:
            if utc(event["startDate"]) not in kicks:
                continue
            url = event["url"]
            try:
                raw, retrieved, observed = download(url)
            except (OSError, ValueError, TypeError, KeyError) as exc:
                entries.append({"source": url, "status": "UNAVAILABLE",
                                "error": getattr(exc, "code", None) or type(exc).__name__})
                continue
            path = directory / f"oddspedia-{url.rsplit('-', 1)[1]}.html"
            atomic_write(path, raw)
            entries.append({"source": url, "status": "CAPTURED", "adapter": "oddspedia",
                            "league": league, "kickoff_at": event["startDate"],
                            "retrieved_at": retrieved.isoformat(), "observed_at": observed.isoformat(),
                            "file": path.name, "sha256": hashlib.sha256(raw).hexdigest()})
    return entries


def load_price_feeds(directory, manifest):
    feeds = []
    for entry in manifest:
        rows = []
        if entry["status"] == "CAPTURED":
            try:
                path = directory / entry["file"]
                if path.parent != directory or path.name != entry["file"]:
                    raise ValueError("Invalid capture path")
                raw = path.read_bytes()
                if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
                    raise ValueError("Price capture digest mismatch")
                rows = raw if entry.get("adapter") == "oddspedia" else json.loads(raw)
            except (OSError, ValueError):
                entry = {**entry, "status": "CAPTURE_UNVERIFIED"}
        feeds.append((entry, rows))
    return feeds


def reuse_price_captures(cache, directory, day, cutoff):
    """Carry intact source captures into the next live run for the same day."""
    manifest = cache / "price-captures" / f"{day}.json"
    try:
        entries = json.loads(manifest.read_bytes())
    except (OSError, ValueError):
        return []
    reused = []
    for entry in entries:
        try:
            digest = entry["sha256"]
            if not isinstance(digest, str) or len(digest) != 64 or any(
                    character not in "0123456789abcdef" for character in digest):
                continue
            observed = utc(entry["retrieved_at"])
            if not cutoff - PRICE_WINDOW <= observed < cutoff:
                continue
            raw = (manifest.parent / digest).read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                continue
            name = f"reused-price-{digest}"
            atomic_write(directory / name, raw)
            reused.append({**entry, "file": name})
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return reused


def remember_price_captures(cache, directory, day, entries):
    root = cache / "price-captures"
    saved = {}
    for entry in entries:
        if entry["status"] != "CAPTURED":
            continue
        name = entry["file"]
        if name != os.path.basename(name):
            continue
        raw = (directory / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest == entry["sha256"]:
            atomic_write(root / digest, raw)
            key = (entry["source"], entry.get("fixture_id"), digest)
            saved[key] = entry
    atomic_write(root / f"{day}.json", json.dumps(list(saved.values())).encode())


def fixture_quotes(feeds, fixture, as_of):
    quotes, attempts = [], []
    cutoff, kickoff = utc(as_of), utc(fixture["kickoff_at"])
    for source, rows in feeds:
        if (source.get("fixture_id") is not None and str(source["fixture_id"]) != str(fixture["event_id"])
                or source.get("league") is not None and source["league"] != fixture["league"]):
            continue
        if source.get("adapter") == "the_odds_api" and source["status"] == "CAPTURED":
            from ex_odds_api_prices import rows as odds_api_rows

            try:
                rows = list(odds_api_rows(rows, source, fixture))
            except (ValueError, TypeError, KeyError, AttributeError):
                source = {**source, "status": "INVALID_SOURCE_CONTENT"}
                rows = []
        found = set()
        if source.get("adapter") == "oddspedia":
            from ex_oddspedia_prices import rows as oddspedia_rows

            try:
                rows = (list(oddspedia_rows(rows, source, fixture))
                        if source["status"] == "CAPTURED" and source["league"] == fixture["league"]
                        and utc(source["kickoff_at"]) == kickoff else [])
            except (ValueError, TypeError, KeyError, AttributeError):
                source = {**source, "status": "INVALID_SOURCE_CONTENT"}
                rows = []
        for row in rows:
            try:
                if (row["league"] != fixture["league"]
                        or str(row["event_id"]) != str(fixture["event_id"])
                        or utc(row["kickoff_at"]) != kickoff
                        or any(norm(row[side]) != norm(fixture[side]) for side in ("home", "away"))
                        or row["status"] != "OPEN" or row["period"] != "FULL_TIME"
                        or (row["selection"], row["line"]) != MARKET_LINES[row["market"]]):
                    continue
                quote = {key: row[key] for key in ("market", "bookmaker", "decimal_odds",
                                                  "observed_at")}
                quote.update(source=source["source"], sha256=source["sha256"])
                if (kickoff - PRICE_WINDOW <= utc(quote["observed_at"])
                        <= utc(source["retrieved_at"]) < cutoff
                        and check_odds(quote, min(cutoff, kickoff).isoformat())["status"] == "VERIFIED_INPUT"):
                    quotes.append(quote)
                    found.add(quote["market"])
            except (TypeError, KeyError, ValueError, AttributeError):
                continue
        attempts.append({"source": source["source"], "status": source["status"],
                         "found_markets": sorted(found),
                         "unresolved": {market: "NO_VALID_EXACT_MARKET" if source["status"] == "CAPTURED"
                                        else source["status"] for market in source.get("requested_markets", MARKET_LINES)
                                        if market not in found}})
    return quotes, attempts
