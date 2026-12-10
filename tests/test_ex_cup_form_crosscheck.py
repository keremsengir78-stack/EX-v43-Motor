import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ex_cup_form_crosscheck import collect_crosschecked, review_cup_pairs
from ex_batch_evidence import form_evidence_batch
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

            rows, sources = collect([match])
            self.assertEqual(({}, {"900": "REVIEWED_PRODUCER_LINEAGE_MISSING"}),
                             review_cup_pairs(root, rows, cutoff, sources, {}, {}))
            expected = dict(fixture_id="900", league="sco.1", home_team="262", away_team="256",
                            kickoff_at=time, home_goals=2, away_goals=1)

            def parser(raw, _):
                json.loads(raw)
                return expected

            observations = []
            lineages = {}
            for index, meta in enumerate((pair["primary"], pair["secondary"])):
                digest = meta["sha256"]
                observations.append({"source": {**meta, "retrieved_at": meta["observed_at"],
                     "size": (root / "raw" / digest).stat().st_size}, "sealed_at": "2026-10-02T01:00:00Z"})
                lineages[digest] = dict(source_url=meta["url"], review_locator="reviewed",
                    producer_id=f"producer-{index}", upstream_ids=[f"upstream-{index}"],
                    reviewed_at="2026-10-02T02:00:00Z", parse_score=parser)

            def review(previous=None):
                return review_cup_pairs(root, rows + rows, cutoff, sources, lineages,
                                        {"900": observations}, previous)

            accepted, _ = review()
            self.assertEqual({"900"}, accepted.keys())
            use = [{"fixture": {"event_id": name, "league": "UCL", "team_ids": manifest["reports"]["UCL"]["records"][0]["teams"]},
                    "domestic_diagnostics": {"home": {"form_sample_event_ids": {
                        "venue_last5": ["900"], "venue_last10": ["900"]}}}}
                   for name in ("target-1", "target-2")]
            batch = form_evidence_batch(use, rows, cutoff, None, cup_form_results=accepted)
            self.assertEqual(1, batch["accepted_independent_events"])
            self.assertEqual(4, batch["form_window_uses"])
            self.assertEqual(1, batch["incremental_review_counts"]["newly_accepted"])
            earlier = dict(batch["events"][0]["review_receipt"], checked_at="2026-10-02T23:00:00Z")
            reused, _ = review({"900": [earlier]})
            batch2 = form_evidence_batch(use, rows, cutoff, None, cup_form_results=reused)
            self.assertEqual(1, batch2["incremental_review_counts"]["reused"])
            self.assertEqual(0, batch2["incremental_review_counts"]["newly_accepted"])
            lineages[pair["secondary"]["sha256"]]["upstream_ids"] = ["upstream-0"]
            self.assertEqual(({}, {"900": "BLOCKED"}), review({"900": [earlier]}))
