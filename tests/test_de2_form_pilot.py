import copy
import json
import unittest

from research.de2_form_pilot import ESPN, decide, sha, utc


class De2FormPilotTests(unittest.TestCase):
    def test_strict_raw_pair(self):
        official = {"league": "de.2", "teams": {"home": "1", "away": "2"}, "score": (2, 0),
                    "kickoff_at": "2026-11-20T17:30:00+00:00",
                    "source": {"url": "https://datencenter.dfb.de/datencenter/2-bundesliga/2026-2027/13"}}
        match = {"id": "99", "date": official["kickoff_at"],
                 "status": {"type": {"name": "STATUS_FULL_TIME", "completed": True}},
                 "competitors": [{"homeAway": "home", "team": {"id": "1"}, "score": "2"},
                                 {"homeAway": "away", "team": {"id": "2"}, "score": "0"}]}

        def check(candidate, row=official):
            raw = json.dumps({"header": {"id": "99", "competitions": [candidate],
                                         "league": {"slug": "ger.2"}, "season": {"year": 2026}}}).encode()
            return decide(row, "99", raw, {"url": ESPN + "99", "sha256": sha(raw),
                          "observed_at": "2026-12-07T00:00:00+00:00"}, utc("2026-12-08T00:00:00Z"))

        self.assertEqual(check(match), "PILOT_ACCEPTED")
        self.assertEqual(check(match, {**official, "league": "de.1"}), "OUTSIDE_PILOT")
        self.assertEqual(decide(official, "99", None, None, None), "ESPN_RAW_UNAVAILABLE")
        self.assertEqual(check({**match, "date": "2026-11-20T17:31:00+00:00"}), "UTC_KICKOFF_CONFLICT")
        self.assertEqual(check({**match, "status": {"type": {"name": "STATUS_IN_PROGRESS", "completed": False}}}),
                         "ESPN_NOT_REGULATION_FULL_TIME")
        reversed_match = copy.deepcopy(match)
        reversed_match["competitors"][0]["team"]["id"] = "2"
        reversed_match["competitors"][1]["team"]["id"] = "1"
        self.assertEqual(check(reversed_match), "DIRECTED_TEAM_ID_CONFLICT")
        conflict = copy.deepcopy(match)
        conflict["competitors"][0]["score"] = "3"
        self.assertEqual(check(conflict), "REGULATION_SCORE_CONFLICT")
