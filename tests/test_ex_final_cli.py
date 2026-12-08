import datetime as dt
import hashlib
import json

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ex_final_cli import archive_rows, read_sealed, utc_days


class FinalCommandTests(unittest.TestCase):
    def test_trt_range_queries_previous_utc_board(self):
        day = dt.date(2026, 12, 8)
        self.assertEqual(utc_days(day, day), [dt.date(2026, 12, 7), day])

    def test_archive_preserves_decisions_and_rejects_tampering(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            table = root / "markets.csv"
            table.write_text("event,kickoff_trt,production_decision,form_audit,production_issues\n"
                             "1,2026-12-09T01:00:00+03:00,PASS,{},[]\n")
            report = root / "report.json"
            report.write_text('{"cutoff":"2026-12-08T08:00:00+00:00"}')
            (root / "seal.json").write_text(json.dumps({"sha256": {
                path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (table, report)}}))
            rows, _ = archive_rows(root)
            self.assertEqual(rows[0]["live_opens_trt"], "2026-12-07T01:00:00+03:00")
            self.assertEqual(rows[0]["production_decision"], "PASS")
            table.write_text("")
            with self.assertRaisesRegex(ValueError, "Seal mismatch"):
                read_sealed(root)

    def test_pending_window_cannot_make_market_ready(self):
        from ex_final_cli import readiness

        row = {
            "league": "de.2", "market": "KG_VAR", "production_score": "BLOCKED",
            "production_decision": "BLOCKED", "production_issues": ["context:unverified"],
            "official_fixture_gate": "FIXTURE_CROSS_VERIFIED",
            "live_opens_trt": "2026-12-09T20:30:00+03:00",
        }
        now = dt.datetime.fromisoformat("2026-12-08T09:00:00+03:00")
        market = readiness([row], ["de.2"], None, now)["de.2"]["KG_VAR"]
        self.assertEqual(market["status"], "BEKLIYOR")
        self.assertEqual(market["fixture_verified"], 1)
        self.assertIsNone(market["settled_joint_samples"])

    def test_form_worklist_deduplicates_archive_and_live_links(self):
        from ex_final_cli import form_queue

        linked = {"fixture": "target", "side": "home", "window": "venue5"}
        row = {"event_id": "past", "status": "BLOCKED", "uses": [linked]}
        queue = form_queue({"past": [("target", "home", "venue5")]}, [{"events": [row]}])
        self.assertEqual(queue["past"]["uses"], [("target", "home", "venue5")])
        self.assertTrue(queue["past"]["pending_review"])

    def test_resume_only_restores_pending_links_from_sealed_matching_scope(self):
        from ex_final_cli import resume_form_queue

        with TemporaryDirectory() as directory:
            root = Path(directory)
            raw = json.dumps({"leagues": ["de.2"], "form_worklist": {
                "1": {"uses": [["target", "home", "venue5"]], "pending_review": True},
                "2": {"uses": [["target", "away", "venue5"]], "pending_review": False},
            }}).encode()
            (root / "report.json").write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            (root / "seal.json").write_text(json.dumps({"sha256": {"report.json": digest}}))
            self.assertEqual(resume_form_queue(root, ["de.2"]),
                             (digest, {"1": {("target", "home", "venue5")}}))
            with self.assertRaisesRegex(ValueError, "different league scope"):
                resume_form_queue(root, ["de.1"])
            (root / "report.json").write_bytes(raw + b" ")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                resume_form_queue(root, ["de.2"])

    def test_research_audit_preserves_blocked_review_and_verifies_documents(self):
        from ex_final_cli import audit_form_research

        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "raw").mkdir()
            document = b"DFB research source"
            sha = hashlib.sha256(document).hexdigest()
            name = f"raw/{sha}.html"
            (root / name).write_bytes(document)
            raw = json.dumps({"form_records": [{"event": "past", "status": "RESEARCH_ONLY",
                              "official": {"source": {"sha256": sha}}}]}).encode()
            (root / "report.json").write_bytes(raw)
            (root / "seal.json").write_text(json.dumps({"sha256": {
                "report.json": hashlib.sha256(raw).hexdigest(), name: sha}}))
            queue = {"past": {"uses": [("target", "home", "venue5")], "review_statuses": ["BLOCKED"]}}
            audit = audit_form_research(root, queue)
            self.assertEqual(audit["matched_worklist_events"], 1)
            self.assertEqual(audit["records"]["past"]["standard_review_statuses"], ["BLOCKED"])
            (root / name).write_bytes(document + b" ")
            with self.assertRaisesRegex(ValueError, "raw document failed SHA-256"):
                audit_form_research(root, queue)
