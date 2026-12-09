from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research.short_form_challenger import forecast_short, prior_challengers, seal_challenger


class ShortFormTests(unittest.TestCase):
    def test_common_scope_correct_venue_and_cutoff(self):
        cutoff = datetime(2026, 12, 9, tzinfo=timezone.utc)
        target = dict(event_id="target", competition="uefa.europa", as_of=cutoff,
                      teams={"home": "H", "away": "A"})
        facts = []
        for i in range(5):
            kickoff = cutoff - timedelta(days=i + 1)
            for teams, key in (({"home": "H", "away": "O"}, "home"),
                               ({"home": "O", "away": "A"}, "away")):
                facts.append(dict(event_id=f"{key}{i}", competition="uefa.europa", teams=teams,
                                  score=(2, 1), kickoff=kickoff, finished=kickoff + timedelta(hours=2),
                                  captured_at=kickoff + timedelta(hours=3)))
        delayed = dict(facts[0], captured_at=cutoff)
        reversed_side = dict(facts[0], teams={"home": "O", "away": "H"})
        incomplete = [delayed, reversed_side, *facts[1:]]
        self.assertNotIn("markets", next(forecast_short(incomplete, [target]))[1])
        _, row = next(forecast_short(facts, [target]))
        self.assertEqual("UEFA_MAIN_COMPETITIONS_BOTH_TEAMS", row["scope"])
        self.assertAlmostEqual(1, row["markets"]["MS1"] + row["markets"]["MS2"] + row["draw"])
        self.assertEqual(5, len(row["sample_ids"]["home"]))

    def test_verified_first_seal_reused_and_tampering_rejected(self):
        cutoff = datetime(2026, 12, 9, tzinfo=timezone.utc)
        item = dict(event_id="target", markets={"MS1": .5}, league="UEL",
                    teams={"home": "H", "away": "A"}, observed_at=cutoff.isoformat(),
                    sealed_at=cutoff.isoformat(), kickoff_at=(cutoff + timedelta(days=1)).isoformat())
        with TemporaryDirectory() as dest:
            path = Path(dest)
            seal_challenger(path, [item], cutoff)
            self.assertEqual({"target": item}, prior_challengers((path, path)))
            (path / "short-form-challenger.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "seal does not match"):
                prior_challengers((path,))
