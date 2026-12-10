import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ex_cup_form_crosscheck import collect_crosschecked
from ex_history_archive import utc


class CupFormCrosscheckTests(unittest.TestCase):
    def test_pair_requires_exact_full_time_match_and_reuses_only_uefa_gaps(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "raw").mkdir()

            def evidence(url, payload, stamp="2026-10-02T00:00:00Z"):
                raw = json.dumps(payload).encode()
                key = hashlib.sha256(raw).hexdigest()
                (root / "raw" / key).write_bytes(raw)
                return dict(url=url, sha256=key, observed_at=stamp)

            time = "2026-10-01T17:00:00Z"
            espn = {"team": {"id": "262"}, "requestedSeason": {"year": 2026}, "events": [{
                "id": "900", "date": time, "season": {"year": 2026}, "league": {"slug": "sco.1"},
                "competitions": [{"id": "900", "date": time,
                   "status": {"type": {"name": "STATUS_FULL_TIME", "completed": True}},
                   "competitors": [{"homeAway": side, "team": {"id": club}, "score": {"value": score}}
                                   for side, club, score in (("home", "262", 2), ("away", "256", 1))]}],
            }]}
            first_url = "https://site.api.espn.com/apis/site/v2/sports/soccer/sco.1/teams/262/schedule?season=2026"
            other_url = "https://raw.githubusercontent.com/openfootball/football.json/rev/2026-27/sco.1.json"
            primary = evidence(first_url, espn)
            match = {"date": "2026-10-01", "time": "18:00", "team1": "Home", "team2": "Away",
                     "score": {"ft": [2, 1]}}
            pair = dict(club="262", league="sco.1", season=2026, primary=primary,
                        aliases={"Home": "262", "Away": "256"}, timezone="Europe/London")
            manifest = dict(reports={"UCL": {"records": [{"teams": {"home": "262", "away": "777"}}]}})
            cutoff = utc("2026-10-03T00:00:00Z")

            def collect(games, stamp="2026-10-02T00:00:00Z"):
                pair["secondary"] = evidence(other_url, {"matches": games}, stamp)
                (root / "pairs.json").write_text(json.dumps([pair]))
                return collect_crosschecked(root, manifest, cutoff, {"262"})

            rows, _ = collect([match])
            self.assertEqual(["900"], [r["event_id"] for r in rows])
            self.assertEqual("ESPN_SCOREBOARD_RESEARCH", rows[0]["evidence_scope"])
            self.assertEqual(rows, collect([match])[0])
            self.assertEqual(([], []), collect_crosschecked(root, manifest, cutoff, {"256"}))
            for invalid in (dict(match, time="19:00"), dict(match, time=None),
                            dict(match, score={"ft": [1, 1]}),
                            dict(match, team1="Away", team2="Home")):
                self.assertEqual([], collect([invalid])[0])
            self.assertEqual([], collect([match, match])[0])
            self.assertEqual([], collect([match], cutoff.isoformat())[0])
