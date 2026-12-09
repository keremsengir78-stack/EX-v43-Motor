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
