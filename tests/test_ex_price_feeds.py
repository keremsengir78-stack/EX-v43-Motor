import datetime as dt
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ex_price_feeds import best_quote, fixture_quotes, load_price_feeds


class PriceFeedsTest(unittest.TestCase):
    def test_second_feed_supplies_exact_price_and_latest_book_offer_wins(self):
        cutoff = "2026-12-11T16:00:00Z"
        fixture = {"event_id": "123", "league": "de.2", "home": "Alpha", "away": "Beta",
                   "kickoff_at": "2026-12-11T17:30:00Z"}
        offer = {**fixture, "market": "KG_VAR", "selection": "YES", "line": None,
                 "status": "OPEN", "period": "FULL_TIME", "bookmaker": "Book A",
                 "decimal_odds": 2.5, "observed_at": "2026-12-11T15:45:00Z"}
        rows = [offer, {**offer, "bookmaker": "Book-A", "decimal_odds": 1.6,
                        "observed_at": "2026-12-11T15:55:00Z"},
                {**offer, "bookmaker": "Book B", "decimal_odds": 1.8},
                {**offer, "bookmaker": "Book C", "selection": "NO"},
                {**offer, "bookmaker": "Book D", "home": "Beta", "away": "Alpha"},
                {**offer, "bookmaker": "Book E", "status": "SUSPENDED"},
                {**offer, "bookmaker": "Book F", "observed_at": "2026-12-11T16:01:00Z"}]
        raw = json.dumps(rows).encode()
        manifest = [{"source": "https://first.example", "status": "UNAVAILABLE"},
                    {"source": "https://second.example", "status": "CAPTURED",
                     "retrieved_at": "2026-12-11T15:59:00Z",
                     "file": "price-feed-1.json", "sha256": hashlib.sha256(raw).hexdigest()}]
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            path = directory / "price-feed-1.json"
            path.write_bytes(raw)
            quotes, attempts = fixture_quotes(load_price_feeds(directory, manifest), fixture, cutoff)
            self.assertEqual(3, len(quotes))
            self.assertEqual("UNAVAILABLE", attempts[0]["status"])
            self.assertEqual(["KG_VAR"], attempts[1]["found_markets"])
            starts = dt.datetime.fromisoformat("2026-12-09T17:30:00+00:00")
            with patch.dict("os.environ", {"EX_PRICE_BOOKMAKERS": ""}):
                self.assertEqual(1.8, best_quote(quotes, "KG_VAR", cutoff,
                                                 starts_at=starts)["decimal_odds"])
            with patch.dict("os.environ", {"EX_PRICE_BOOKMAKERS": "Book A"}):
                self.assertEqual(1.6, best_quote(quotes, "KG_VAR", cutoff,
                                                 starts_at=starts)["decimal_odds"])
            path.write_bytes(b"[]")
            quotes, attempts = fixture_quotes(load_price_feeds(directory, manifest), fixture, cutoff)
            self.assertEqual([], quotes)
            self.assertEqual("CAPTURE_UNVERIFIED", attempts[1]["status"])

    def test_oddspedia_requires_exact_match_market_line_and_named_bookmaker(self):
        import json

        from ex_oddspedia_prices import ROOT, rows

        fixture = {"event_id": "123", "league": "de.2", "home": "Alpha", "away": "Beta",
                   "kickoff_at": "2026-12-11T17:30:00Z"}
        source = {"source": ROOT + "/football/alpha-beta-123",
                  "observed_at": "2026-12-11T16:10:00Z"}
        event = {"@type": "SportsEvent", "url": source["source"], "sport": "Football",
                 "eventStatus": "https://schema.org/EventScheduled", "startDate": fixture["kickoff_at"],
                 "homeTeam": {"name": "Alpha"}, "awayTeam": {"name": "Beta"}}
        league = {"@type": "BreadcrumbList", "itemListElement": [
            {"item": {"@id": ROOT + "/football/germany/2-bundesliga"}}]}

        def script(value):
            return f'<script type="application/ld+json">{json.dumps(value)}</script>'

        def box(selection, value, book="Book A"):
            attribution = (f'<div class="odd-box-with-label__bookmaker-image"><img alt="{book}"></div>'
                           if book else "")
            return (f'<div class="odd-box-with-label">{attribution}'
                    f'<div class="odd-box-with-label__label">{selection}</div>'
                    f'<div class="odd-box-with-label__value">{value}</div></div>')

        def line(number, content):
            return (f'<div class="matchup-handicap-line">'
                    f'<div class="matchup-handicap-line-info">{number}</div>{content}</div>')

        def card(title, content):
            return (f'<div class="matchup-odds-comparison-card">'
                    f'<button class="matchup-odds-comparison-card__header">{title}</button>{content}</div>')

        html = (script(league) + script(event)
                + card("Total Goals", line(2.5, box("Over", "1.82") + box("Under", "1.99"))
                       + line(2.75, box("Over", "2.20")))
                + card("Both Teams to Score", box("Yes", "1.67") + box("No", "2.23")
                       + box("Yes", "2.00", None))).encode()
        offers = list(rows(html, source, fixture))
        self.assertEqual([("2.5_UST", 1.82), ("KG_VAR", 1.67)],
                         [(offer["market"], offer["decimal_odds"]) for offer in offers])
        self.assertEqual([], list(rows(html, source, {**fixture, "home": "Beta", "away": "Alpha"})))

    def test_backup_batches_event_catalogue_and_checks_exact_prices(self):
        from ex_odds_api_prices import capture

        now = dt.datetime.fromisoformat("2026-12-10T16:00:00+00:00")
        fixture = {"event_id": "123", "league": "UEL", "home": "Alpha", "away": "Beta",
                   "kickoff_at": "2026-12-10T20:00:00Z"}
        event = {"id": "provider_123", "sport_key": "soccer_uefa_europa_league",
                 "home_team": "Alpha", "away_team": "Beta", "commence_time": fixture["kickoff_at"]}
        result = {**event, "bookmakers": [{"title": "Test Book", "markets": [
            {"key": "alternate_totals", "last_update": "2026-12-10T15:59:00Z", "outcomes": [
                {"name": "Over", "point": 2.5, "price": 1.19}, {"name": "Over", "point": 3.5, "price": 2.42}]},
            {"key": "btts", "last_update": "2026-12-10T15:59:00Z", "outcomes": [
                {"name": "No", "price": 2.1}, {"name": "Yes", "price": 1.77}]},
            {"key": "btts", "last_update": "2026-12-07T19:59:00Z", "outcomes": [
                {"name": "Yes", "price": 9.9}]},
        ]}]}
        with TemporaryDirectory() as tmp, patch.dict("os.environ", {"EX_ODDS_API_KEY": "fixture-key"}), \
                patch("ex_odds_api_prices.download", side_effect=[json.dumps([event]).encode(),
                                                                json.dumps(result).encode()]) as fetch:
            directory = Path(tmp)
            other = {**fixture, "event_id": "124", "home": "Other"}
            manifest = capture(directory, [(fixture, {"2.5_UST", "KG_VAR"}), (other, {"KG_VAR"})],
                               clock=lambda: now)
            self.assertEqual(2, fetch.call_count)
            self.assertNotIn("fixture-key", repr(manifest))
            self.assertEqual("FIXTURE_NOT_UNIQUELY_MATCHED", manifest[1]["status"])
            quotes, _ = fixture_quotes(load_price_feeds(directory, manifest), fixture,
                                       (now + dt.timedelta(seconds=1)).isoformat())
            self.assertEqual({"2.5_UST": 1.19, "KG_VAR": 1.77},
                             {q["market"]: q["decimal_odds"] for q in quotes})
            from ex_fixture_odds import check_odds
            self.assertEqual("PASS_ODDS_1_19_OR_LOWER", check_odds(quotes[0], fixture["kickoff_at"])["decision"])

    def test_72_hour_boundary_and_mean_of_distinct_bookmakers(self):
        from ex_price_feeds import PRICE_WINDOW, eligible_book_quotes, reported_price

        kickoff = dt.datetime(2026, 12, 13, 20, tzinfo=dt.timezone.utc)
        cutoff = kickoff - dt.timedelta(hours=60)
        start = kickoff - PRICE_WINDOW
        def quote(book, price, stamp):
            return dict(market="MS1", bookmaker=book, decimal_odds=price,
                        observed_at=stamp.isoformat(), source="https://example.com")

        candidates = [quote("Book A", 1.9, start), quote("Book-A", 1.2, start + dt.timedelta(hours=1)),
                      quote("Book B", 1.4, start), quote("Old", 3.0, start - dt.timedelta(seconds=1)),
                      quote("Future", 3.0, cutoff)]
        with patch.dict("os.environ", {"EX_PRICE_BOOKMAKERS": ""}):
            eligible = eligible_book_quotes(candidates, "MS1", cutoff.isoformat(), starts_at=start)
            self.assertEqual(2, len(eligible))
            self.assertAlmostEqual(1.3, reported_price(eligible)["reported_decimal_odds"])
            self.assertEqual("SINGLE_BOOKMAKER", reported_price(eligible[:1])["reported_price_method"])
            self.assertIsNone(reported_price([])["reported_decimal_odds"])
            eligible.append(quote("Book C", 1.9, start))
            self.assertAlmostEqual(1.5, reported_price(eligible)["reported_decimal_odds"])

    def test_reuses_successful_capture_only_while_current_and_intact(self):
        from ex_price_feeds import remember_price_captures, reuse_price_captures

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache, first, second = (root / name for name in ("cache", "first", "second"))
            first.mkdir()
            second.mkdir()
            raw = b"[]"
            (first / "source.json").write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            timestamp = dt.datetime(2026, 12, 11, 10, tzinfo=dt.timezone.utc)
            entry = {"source": "https://example.com", "status": "CAPTURED",
                     "file": "source.json", "sha256": digest, "retrieved_at": timestamp.isoformat()}
            remember_price_captures(cache, first, timestamp.date(),
                                    [entry, {"status": "UNAVAILABLE"}])
            later = timestamp + dt.timedelta(hours=1)
            reused, = reuse_price_captures(cache, second, timestamp.date(), later)
            self.assertEqual(raw, (second / reused["file"]).read_bytes())
            self.assertEqual(timestamp.isoformat(), reused["retrieved_at"])
            self.assertEqual([], reuse_price_captures(cache, second, timestamp.date(),
                                                     timestamp + dt.timedelta(hours=73)))
            (cache / "price-captures" / digest).write_bytes(b"changed")
            self.assertEqual([], reuse_price_captures(cache, second, timestamp.date(), later))
