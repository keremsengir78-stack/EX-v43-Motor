from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from ex_history_archive import utc
from research.open_criteria_queue import apply_evidence, pending


class OpenCriteriaQueueTests(unittest.TestCase):
    def test_sealed_change_is_idempotent_and_waits_for_its_trigger(self):
        start = "2026-12-13T20:00:00Z"
        item = {"id": "uefa", "criterion": 6, "job": "daily-v1", "status": "WAITING_TIME",
                "not_before": start, "fixtures": []}
        state = {"items": [item]}
        self.assertFalse(pending(state, "daily-v1", utc("2026-12-13T19:59:59Z")))
        self.assertEqual([item], pending(state, "daily-v1", utc(start)))
        self.assertFalse(pending(state, "daily-de2", utc(start)))
        update = {"id": "uefa", "file": "report.json", "observed_at": start,
                  "source": "test sealed report", "status": "WAITING_INPUT", "next_trigger": "new fixture"}
        with TemporaryDirectory() as directory:
            archive = Path(directory)
            raw = b'{"fixtures":0}'
            file = archive / "report.json"
            file.write_bytes(raw)
            (archive / "seal.json").write_text(json.dumps({"sha256": {"report.json": sha256(raw).hexdigest()}}))
            self.assertEqual(["uefa"], apply_evidence(state, archive, [update]))
            unchanged = json.dumps(state)
            self.assertEqual([], apply_evidence(state, archive, [update]))
            self.assertEqual(unchanged, json.dumps(state))
            file.write_bytes(b'{"fixtures":1}')
            with self.assertRaisesRegex(ValueError, "original seal"):
                apply_evidence(state, archive, [update])
            self.assertEqual(unchanged, json.dumps(state))
