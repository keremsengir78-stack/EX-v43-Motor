import hashlib
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from ex_daily_research import corroborated_fixture, daily_analysis
from ex_history_archive import HistoryArchive, utc
from ex_history_sources import ESPN
from ex_official_calendar_intake import CalendarIntake, refresh_de2_calendar


class CalendarIntakeTests(unittest.TestCase):
    package = Path(__file__).resolve().parents[1] / 'evidence/dfb-2026-27-matchday-14'

    def test_offline_intake_of_nine_and_exact_directed_match(self):
        intake = CalendarIntake([self.package, self.package])
        self.assertFalse(intake.errors)
        self.assertEqual(9, len(intake.matches))
        self.assertEqual(1, len(intake.sources))
        board = dict(url=f'{ESPN}/ger.2/scoreboard?dates=20261205',
                     sha256=hashlib.sha256(b'controlled').hexdigest(),
                     retrieved_at='2026-12-04T14:00:00+00:00')
        fixture = dict(league='de.2', date='2026-12-05', event_id='401885032',
                       home='Karlsruher SC', away='Holstein Kiel',
                       team_ids={'home': '4471', 'away': '7884'},
                       kickoff_at='2026-12-05T12:00:00+00:00',
                       fixture_source=board['url'], fixture_checked_at=board['retrieved_at'])
        cutoff = utc('2026-12-04T14:30:00+00:00')
        stamp = fixture['kickoff_at']
        event_id = fixture['event_id']
        match = {'id':event_id,'date':stamp,'competitors':[
            {'homeAway':side,'team':{'id':club}} for side,club in fixture['team_ids'].items()]}
        event = {'id':event_id,'date':stamp,'competitions':[match],
                 'status':{'type':{'name':'STATUS_SCHEDULED'}}}
        self.assertTrue(intake.unique_provider_event(fixture, [event]))
        self.assertFalse(intake.unique_provider_event(fixture, [event, event]))
        self.assertFalse(intake.unique_provider_event(fixture, [{**event, 'status':{'type':{'name':'STATUS_POSTPONED'}}}]))
        reference = corroborated_fixture(fixture, board, cutoff, calendar_intake=intake)
        self.assertEqual('FIXTURE_CROSS_VERIFIED', reference['status'])
        self.assertEqual('2419451', reference['sources'][1]['official_event_id'])
        self.assertIsNone(intake.match({**fixture,'team_ids':{'home':'7884','away':'4471'}},board,cutoff))
        self.assertIsNone(intake.match(fixture, board, utc(stamp)))
        self.assertIsNone(intake.match(fixture, board, utc('2026-12-04T14:10:00Z')))

    def test_de2_live_calendar_accepts_only_a_fresh_exact_match(self):
        cutoff = utc("2026-12-04T14:30:00Z")
        board = {"url": f"{ESPN}/ger.2/scoreboard?dates=20261205",
                 "sha256": "1" * 64, "retrieved_at": "2026-12-04T14:00:00Z"}
        fixture = {"league": "de.2", "date": "2026-12-05", "event_id": "401885032",
                   "home": "Karlsruher SC", "away": "Holstein Kiel",
                   "team_ids": {"home": "4471", "away": "7884"},
                   "kickoff_at": "2026-12-05T12:00:00Z", "fixture_source": board["url"],
                   "fixture_checked_at": board["retrieved_at"]}
        summary = {"url": f"{ESPN}/ger.2/summary?event=401885032",
                   "retrieved_at": board["retrieved_at"], "sha256": "2" * 64}
        with TemporaryDirectory() as temp:
            root = Path(temp)
            archive = HistoryArchive(root / "cache", 1, fetch=lambda _: (self.package/"dfb.html").read_bytes(),
                                     clock=lambda: utc("2026-12-04T14:15:00Z"))
            paths, issues = refresh_de2_calendar([self.package], [fixture], archive, root, cutoff)
            self.assertEqual([], issues)
            self.assertEqual(1, len(paths))
            intake = CalendarIntake([*paths, self.package])
            valid = daily_analysis(fixture, None, None, cutoff, board_evidence=board,
                                   observations={"summary_source": summary}, calendar_intake=intake)
            self.assertEqual("DE2_DFB_ESPN_LIVE_FIXTURE", valid["ingestion_acceptance"]["scope"])
            self.assertNotIn("second_source:unverified", valid["auto_control_by_market"]["MS1"]["issues"])
            wrong = daily_analysis(fixture, None, None, cutoff, board_evidence=board,
                                   observations={"summary_source": {**summary, "url": summary["url"] + "0"}},
                                   calendar_intake=intake)
            self.assertIsNone(wrong["ingestion_acceptance"])

    def test_changed_raw_or_extracted_identity_is_rejected_without_stopping_other_packages(self):
        with TemporaryDirectory() as temp:
            copy = Path(temp) / 'package'
            shutil.copytree(self.package, copy)
            manifest = copy / 'fixtures.json'
            data = json.loads(manifest.read_bytes())
            data['fixtures'][0]['source_match_id'] = 'forged'
            manifest.write_text(json.dumps(data))
            intake = CalendarIntake([copy, self.package])
            self.assertEqual(1,len(intake.errors))
            self.assertEqual(9,len(intake.matches))
            (copy/'dfb.html').write_bytes(b'changed')
            intake = CalendarIntake([copy])
            self.assertEqual(1,len(intake.errors))
            self.assertFalse(intake.matches)

    def test_knvb_club_codes_are_not_official_event_ids(self):
        package = self.package.parent / "knvb-kkd-2026-12-06"
        intake = CalendarIntake([package, self.package])
        self.assertEqual([], intake.errors)
        self.assertEqual(4, len(intake.pending))
        self.assertEqual({"MISSING_OFFICIAL_EVENT_ID"},
                         {p["reason"] for p in intake.pending.values()})
        self.assertEqual(9, len(intake.matches))

    def test_two_day_target_crosses_utc_and_year_boundaries(self):
        from research.prematch_evidence_review import next_trt_days

        self.assertEqual(("2027-01-01", "2027-01-02"),
                         next_trt_days(utc("2026-12-30T22:15:00Z")))
