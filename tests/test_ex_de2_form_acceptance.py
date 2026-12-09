from collections import defaultdict
import json
import unittest

from ex_batch_evidence import form_evidence_batch
from ex_daily_research import daily_analysis
from ex_de2_form_acceptance import ARCHIVES, approved_results
from ex_history_archive import utc


class De2FormAcceptanceTests(unittest.TestCase):
    def test_replayed_pairs_complete_production_form_without_claiming_independence(self):
        package = approved_results()
        self.assertEqual(108, len(package))
        by_team = defaultdict(list)
        facts = []
        for event, (observed, proof) in package.items():
            fact = {"event_id": event, "competition": "ger.2", "teams": proof["teams"],
                    "kickoff": utc(proof["kickoff"]), "score": proof["score"],
                    "finished": observed, "captured_at": observed}
            facts.append(fact)
            for team in fact["teams"].values():
                by_team[team].append(fact)

        reference = json.loads((ARCHIVES / "de2-pilot-connected-dry-20261208" /
                                "2026-12-11" / "daily-analysis.json").read_bytes())
        cutoff = utc(reference[0]["as_of"])
        rows = [daily_analysis(row["fixture"], None, None, cutoff,
                               by_team=by_team, de2_form_results=package) for row in reference]
        self.assertEqual(2, len(rows))
        for row in rows:
            decision = row["auto_control_by_market"]["MS1"]
            self.assertNotIn("historical_samples:incomplete", decision["issues"])
            self.assertIn("second_source:unverified", decision["issues"])
            self.assertFalse(decision["ex_final_allowed"])
        batch = form_evidence_batch(rows, facts, cutoff, None, de2_form_results=package)
        self.assertEqual(108, batch["accepted_de2_dfb_espn_events"])
        self.assertEqual(0, batch["accepted_independent_events"])

        incomplete = daily_analysis(reference[0]["fixture"], None, None, cutoff,
                                    by_team=by_team, de2_form_results={})
        self.assertIn("historical_samples:incomplete",
                      incomplete["auto_control_by_market"]["MS1"]["issues"])
