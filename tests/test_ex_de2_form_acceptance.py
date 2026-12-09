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

    def test_missing_batch_event_is_fetched_once_and_replayed_from_cache(self):
        from datetime import timedelta
        import gzip
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from ex_de2_form_acceptance import collect_missing_form
        from ex_history_archive import HistoryArchive

        package = approved_results()
        facts = [{"event_id": event, "competition": "ger.2", "teams": proof["teams"],
                  "kickoff": utc(proof["kickoff"]), "score": proof["score"],
                  "finished": observed, "captured_at": observed}
                 for event, (observed, proof) in package.items()]
        ref = json.loads((ARCHIVES / "de2-pilot-connected-dry-20261208" /
                          "2026-12-11" / "daily-analysis.json").read_bytes())
        fixtures = [{**row["fixture"], "teams": row["fixture"]["team_ids"]} for row in ref]
        event, (_, proof) = next(iter(package.items()))
        seed = {key: value for key, value in package.items() if key != event}
        dfb = ARCHIVES / "ex-final-form-dfb-replay-20261208" / "raw"
        espn = ARCHIVES / "de2-dfb-espn-form-pilot-20261208" / "espn"
        raw = {
            proof["dfb"]["url"]: (dfb / f'{proof["dfb"]["sha256"]}.html').read_bytes(),
            proof["espn"]["url"]: gzip.decompress((espn / f"{event}.json.gz").read_bytes()),
        }
        cutoff = utc(ref[0]["as_of"])
        requested = []

        def fetch(url):
            requested.append(url)
            return raw.get(url, b"<html></html>")

        with TemporaryDirectory() as tmp, patch("ex_de2_form_acceptance.approved_results", return_value=seed):
            archive = HistoryArchive(Path(tmp), 40, fetch=fetch, clock=lambda: cutoff)
            _, first = collect_missing_form(fixtures, facts, archive, cutoff, live=True)
            self.assertEqual((1, 1, {}), (first["needed"], first["new"], first["pending"]))
            self.assertEqual(1, requested.count(proof["espn"]["url"]))
            later = cutoff + timedelta(minutes=1)
            archive = HistoryArchive(Path(tmp), 0, clock=lambda: later)
            results, second = collect_missing_form(fixtures, facts, archive, later, live=False)
            self.assertEqual((1, 0, 0), (second["reused"], second["new"], second["requests"]))
            self.assertEqual(proof["score"], results[event][1]["score"])
