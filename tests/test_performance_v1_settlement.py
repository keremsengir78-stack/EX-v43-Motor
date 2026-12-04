import io
import json
from contextlib import redirect_stdout
from unittest import TestCase
from unittest.mock import patch

from ex_history_archive import utc
from research.performance_v1_settlement import main


class SettlementCommandTests(TestCase):
    def test_two_markets_share_a_single_waiting_fixture_and_do_not_fetch(self):
        record = {"kickoff_at": "2099-12-04T17:00:00Z", "sealed_at": "2099-12-04T15:00:00Z",
                  "teams": {"home": "1", "away": "2"}, "competition": "en.1"}
        stdout = io.StringIO()
        with (
            patch("research.performance_v1_settlement.sealed_predictions",
                  return_value={("12", "MS1"): record, ("12", "MS2"): record}),
            patch("research.performance_v1_settlement.sealed_file", return_value={
                "fixtures": [{"event_id": "12", "names": {"home": "A", "away": "B"}}]}),
            patch("research.performance_v1_settlement.archive_history"),
            patch("research.performance_v1_settlement.HistoryArchive") as source,
            redirect_stdout(stdout),
        ):
            main(["original", "settlements", "--auto-official"])
        source.assert_not_called()
        report = json.loads(stdout.getvalue())
        self.assertEqual(1, report["sealed_fixtures"])
        self.assertEqual(0, report["due_for_score_review"])
        self.assertEqual("AWAITING_FULL_TIME", report["pending"][0]["reason"])

    def test_verified_existing_result_never_enters_network_queue(self):
        record = {"fixture_id":"12", "market":"MS1", "kickoff_at":"2026-11-20T17:00:00Z",
                  "sealed_at":"2026-11-20T15:00:00Z","teams":{"home":"1","away":"2"},
                  "competition":"en.1"}
        verified = {"league":"en.1", "teams":record["teams"], "kickoff":record["kickoff_at"],
                    "settled_at":"2026-11-20T19:03:00Z", "score":[2,1], "labels":{"MS1":1}}

        def archived(_packs, _facts, _now, *, verified_outcomes, conflicts):
            verified_outcomes["12"] = (utc("2026-11-20T19:10:00Z"), verified, None)

        stdout = io.StringIO()
        with (
            patch("research.performance_v1_settlement.sealed_predictions", return_value={("12","MS1"):record}),
            patch("research.performance_v1_settlement.sealed_file", return_value={
                "fixtures":[{"event_id":"12","names":{"home":"A","away":"B"}}]}),
            patch("research.performance_v1_settlement.archive_history", side_effect=archived),
            patch("research.performance_v1_settlement.HistoryArchive") as source,
            redirect_stdout(stdout),
        ):
            main(["original","settlements","--auto-official"])
        source.assert_not_called()
        report = json.loads(stdout.getvalue())
        self.assertEqual(1, report["paired_markets"])
        self.assertEqual(0, report["new_verified"])
