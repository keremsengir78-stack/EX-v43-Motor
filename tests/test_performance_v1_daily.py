import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research.performance_v1_daily import main


class DailyV1Tests(unittest.TestCase):
    def test_existing_seal_is_preserved(self):
        with TemporaryDirectory() as work:
            output = Path(work)
            seal = output / "seal.json"
            seal.write_bytes(b"original seal")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(["original", "settlements", str(output), "cache", "facts"])
            self.assertEqual(b"original seal", seal.read_bytes())
