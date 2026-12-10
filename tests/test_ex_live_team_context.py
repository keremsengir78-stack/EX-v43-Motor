from datetime import timedelta
from tempfile import TemporaryDirectory
import json
import unittest

from ex_history_archive import HistoryArchive, utc
from ex_live_team_context import collect_live_team_context


class LiveTeamContextTests(unittest.TestCase):
    def test_each_run_queries_both_teams_and_binds_only_timely_relevant_leads(self):
        now = utc("2026-12-10T10:00:00Z")
        kickoff = "2026-12-10T20:00:00Z"
        calls = []

        def fetch(url):
            calls.append(url)
            if "team=20&" in url:
                raise OSError("source unavailable")
            article = {"headline": "Injury update and expected line-up", "published": "2026-12-10T09:00:00Z",
                       "categories": [{"type": "team", "teamId": 10}, {"type": "event", "eventId": 100}]}
            return json.dumps({"articles": [article, {**article, "published": "2026-12-10T11:00:00Z"},
                                           {**article, "categories": [{"type": "team", "teamId": 99}]}]}).encode()

        fixtures = [{"event_id": event, "kickoff_at": kickoff, "teams": {"home": "10", "away": "20"}}
                    for event in ("100", "101")]
        fixtures.append({"event_id": "ended", "kickoff_at": (now-timedelta(hours=1)).isoformat(),
                         "teams": {"home": "10", "away": "20"}})
        manifest = {"reports": {"UEL": {"records": fixtures}}}
        with TemporaryDirectory() as tmp:
            clock = lambda: now
            first = collect_live_team_context(HistoryArchive(tmp, 4, fetch=fetch, clock=clock), manifest)
            self.assertEqual(2, len(calls))
            self.assertEqual({"100", "101"}, first.keys())
            home = first["100"]["teams"]["home"]["topics"]
            self.assertEqual("REVIEW_REQUIRED", home["rotation"]["status"])
            self.assertEqual(["EVENT_TAG"], [x["binding"] for x in home["important_absences"]["leads"]])
            other = first["101"]["teams"]["home"]["topics"]["important_absences"]
            self.assertEqual("TEAM_ONLY", other["leads"][0]["binding"])
            self.assertEqual("UNKNOWN", first["100"]["teams"]["away"]["topics"]["rotation"]["status"])
            now += timedelta(minutes=6)
            again = collect_live_team_context(HistoryArchive(tmp, 4, fetch=fetch, clock=clock), manifest)
            self.assertEqual(4, len(calls))
            self.assertNotEqual(first["100"]["teams"]["home"]["source"]["retrieved_at"],
                                again["100"]["teams"]["home"]["source"]["retrieved_at"])
