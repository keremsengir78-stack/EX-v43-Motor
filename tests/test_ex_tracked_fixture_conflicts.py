import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ex_history_archive import HistoryArchive, utc
from ex_history_sources import ESPN
from run_ex_prospective_pipeline import read_tracked_fixtures


class TrackedFixtureConflictTests(unittest.TestCase):
    def test_conflict_quarantines_only_affected_event_and_scopes_leagues(self):
        observed = utc("2026-12-09T17:00:00Z")
        kickoff = "2026-12-10T20:00:00Z"

        def event(key, time):
            return {"id": key, "date": time, "status": {"type": {"state": "pre"}},
                    "season": {"year": 2026}, "competitions": [{"id": key, "date": time,
                        "competitors": [{"homeAway": side, "team": {"id": team, "displayName": team}}
                                        for side, team in (("home", "12"), ("away", "33"))]}]}

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for index, time in enumerate((kickoff, "2026-12-10T21:00:00Z", kickoff)):
                pack = root / str(index)
                store = HistoryArchive(pack / "pregame-cache", 0, clock=lambda: observed)
                url = f"{ESPN}/ger.2/scoreboard?dates=20261210"
                raw = json.dumps({"leagues": [{"slug": "ger.2"}],
                                  "events": [event("501", time), event("502", kickoff)]}).encode()
                meta = store.import_capture(url, raw, observed, store.digest(raw))
                (pack / "receipt.json").write_text(json.dumps({"created_at": "2026-12-09T18:00:00Z"}))
                (pack / "capture.json").write_text(json.dumps(dict(day="2026-12-10",
                    reports={"de.2": {"board": meta}, "UCL": {"board": {"not": "in scope"}}})))
            conflicts = {}
            rows = read_tracked_fixtures(root, set(), leagues=["de.2"], conflicts=conflicts)
            self.assertEqual(["502"], [row["event_id"] for row in rows])
            self.assertEqual("ARCHIVED_FIXTURE_IDENTITY_CONFLICT", conflicts["501"]["reason"])
            self.assertEqual([kickoff, "2026-12-10T21:00:00Z"],
                             [r["kickoff"].replace("+00:00", "Z") for r in conflicts["501"]["observations"]])
