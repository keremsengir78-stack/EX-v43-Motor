import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from ex_batch_evidence import batch_source_loader, form_evidence_batch, prior_form_reviews
from ex_history_archive import utc


class BatchEvidenceTests(TestCase):
    def test_replays_one_pair_and_links_all_actual_form_uses(self):
        kickoff = "2026-11-20T18:00:00Z"
        fact = {"event_id": "10", "competition": "ger.2", "kickoff": utc(kickoff),
                "teams": {"home": "2", "away": "3"}, "score": (1, 0)}
        daily = [{"fixture": {"event_id": event, "league": "de.2", "team_ids": fact["teams"]},
                  "domestic_diagnostics": {"home": {"form_sample_event_ids": {
                      "venue_last5": ["10"], "venue_last10": ["10"]}}}}
                 for event in ("11", "12")]
        expected = {"fixture_id": "10", "league": "de.2", "home_team": "2", "away_team": "3",
                    "kickoff_at": kickoff, "home_goals": 1, "away_goals": 0}
        captures = [{"url": f"https://{host}/match", "sha256": digit * 64,
                     "retrieved_at": "2026-11-20T21:00:00Z", "size": 3}
                    for host, digit in (("a.example", "a"), ("b.example", "b"))]
        reviewed = {r["sha256"]: {"source_url": r["url"], "review_locator": r["url"],
                                  "producer_id": r["url"], "upstream_ids": [r["url"]],
                                  "reviewed_at": "2026-11-20T22:00:00Z",
                                  "parse_score": lambda *_: expected} for r in captures}
        pair = [{"source": r, "sealed_at": "2026-11-21T00:00:00Z"} for r in captures]
        raw = Mock(return_value=(b"raw", utc(captures[0]["retrieved_at"])))
        loader = batch_source_loader(raw)
        with patch.dict("ex_batch_evidence.APPROVED_FORM_OBSERVATIONS", {"10": pair}), \
                patch.dict("ex_batch_evidence.APPROVED_FORM_LINEAGES", reviewed):
            cutoff = utc("2026-11-22T00:00:00Z")
            result = form_evidence_batch(daily, [fact], cutoff, loader)
            self.assertEqual(1, result["accepted_independent_events"])
            self.assertEqual(4, len(result["events"][0]["uses"]))
            self.assertEqual(2, raw.call_count)
            self.assertEqual({"de.2": 2}, result["missing_bilateral_context_by_league"])
            self.assertEqual(1, result["incremental_review_counts"]["newly_accepted"])
            with TemporaryDirectory() as temp:
                path = Path(temp) / "1" / "forecasts" / "form-evidence-batch.json"
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps(result))
                prior = prior_form_reviews(Path(temp))
            second_loader = batch_source_loader(raw)
            repeated = form_evidence_batch(daily, [fact], cutoff, second_loader, previous_reviews=prior)
            self.assertEqual(1, repeated["incremental_review_counts"]["reused"])
            self.assertEqual(0, repeated["incremental_review_counts"]["newly_accepted"])
            self.assertEqual(2, raw.call_count)
            linked = form_evidence_batch(daily[:1], [fact], cutoff, second_loader, previous_reviews=prior)
            self.assertEqual(2, len(linked["events"][0]["uses"]))
            self.assertEqual(2, raw.call_count)
            pair[0]["source"] = {**pair[0]["source"], "sha256": "c" * 64}
            reviewed["c" * 64] = {**reviewed[captures[0]["sha256"]]}
            with patch.dict("ex_batch_evidence.APPROVED_FORM_LINEAGES", {"c" * 64: reviewed["c" * 64]}):
                changed = form_evidence_batch(daily, [fact], cutoff, second_loader, previous_reviews=prior)
                self.assertEqual(1, changed["incremental_review_counts"]["reexamined"])
                self.assertEqual(1, changed["incremental_review_counts"]["newly_accepted"])
            pair[0]["source"] = captures[0]
            reviewed[captures[0]["sha256"]]["upstream_ids"] = [captures[1]["url"]]
            blocked = form_evidence_batch(daily, [fact], cutoff, loader, previous_reviews=prior)
            self.assertEqual(1, blocked["incremental_review_counts"]["reexamined"])
            self.assertEqual(0, blocked["accepted_independent_events"])
            self.assertEqual(4, raw.call_count)
