from datetime import datetime, timedelta, timezone
import unittest

from research.division_transition import forecast_transitions, reviewed_cottbus_history


class DivisionTransitionTests(unittest.TestCase):
    def test_previous_tier_respects_direction_venue_and_observation_cutoff(self):
        cutoff = datetime(2026, 12, 10, tzinfo=timezone.utc)
        target = dict(event_id="target", competition="ger.2", kickoff=cutoff + timedelta(days=1),
                      as_of=cutoff, teams={"home": "up", "away": "down"})
        facts = []

        def add(league, kickoff, teams, score, *, captured=None):
            event = str(len(facts))
            facts.append(dict(event_id=event, competition=league, teams=dict(zip(("home", "away"), teams)),
                              score=score, kickoff=kickoff, finished=kickoff + timedelta(hours=2),
                              captured_at=captured or kickoff + timedelta(hours=3)))
            return event

        current = datetime(2026, 9, 1, tzinfo=timezone.utc)
        past = current.replace(year=2025)
        for index in range(30):
            add("ger.2", current + timedelta(days=index), ("up", "down"), (2, 1))
            add("ger.3", past + timedelta(days=index), ("up", "opponent"), (3, 1))
            add("ger.1", past + timedelta(days=index), ("opponent", "down"), (1, 2))
        wrong_side = add("ger.3", past, ("opponent", "up"), (4, 0))
        late = add("ger.1", past, ("opponent", "down"), (4, 0), captured=cutoff)
        _, candidate = next(forecast_transitions(facts, [target]))
        self.assertEqual("PROMOTED", candidate["sides"]["home"]["transition"])
        self.assertEqual("RELEGATED", candidate["sides"]["away"]["transition"])
        self.assertNotIn(wrong_side, candidate["sides"]["home"]["samples"]["previous_venue"])
        self.assertNotIn(late, candidate["sides"]["away"]["samples"]["previous_venue"])
        self.assertEqual((3, 1), candidate["sides"]["home"]["previous_venue_rates"])
        self.assertAlmostEqual(1, candidate["markets"]["MS1"] + candidate["markets"]["MS2"] + candidate["draw"])

    def test_real_cottbus_archive_has_six_previous_away_scores(self):
        history = reviewed_cottbus_history()
        self.assertEqual(6, len({row["event_id"] for row in history}))
        self.assertTrue(all(row["teams"]["away"] == "123" and row["competition"] == "ger.3" for row in history))
