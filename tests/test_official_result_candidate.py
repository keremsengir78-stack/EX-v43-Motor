from pathlib import Path
import json
import unittest

from ex_history_archive import utc
from research.official_result_candidate import admit, dfb_results


class CandidateResultTests(unittest.TestCase):
    def test_real_document_and_conflict_paths(self):
        path=Path("evidence/dfb-2026-27-matchday-13")
        source=json.loads((path/"report.json").read_bytes())["sources"]["dfb13.html"]
        raw=(path/"dfb13.html").read_bytes()
        cutoff=utc("2026-12-05T00:00:00Z")
        rows=list(dfb_results(raw,source,cutoff))
        self.assertEqual(9,len(rows))
        with self.assertRaises(ValueError):
            list(dfb_results(raw+b"x",source,cutoff))
        target={**rows[0],"event":"espn"}
        self.assertEqual("ACCEPTED_OFFICIAL_RESEARCH_ONLY",admit([target],rows,{})[0]["status"])
        self.assertEqual("SCORE_CONFLICT",admit([target],rows,{"espn":[{**target,"score":(1,0)}]})[0]["status"])
        self.assertEqual("PROVIDER_IDENTITY_CONFLICT",admit([target],rows,{"espn":[{
            **target,"teams":dict(home=target["teams"]["away"],away=target["teams"]["home"])}]})[0]["status"])
        self.assertEqual("AMBIGUOUS_IDENTITY",admit([target],rows+rows[:1],{})[0]["status"])
