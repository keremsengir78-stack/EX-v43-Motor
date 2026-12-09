import contextlib
import csv
import io
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research.performance_v1_daily import main, observed_league_reference
from research.research_directions import write_directions


class DailyV1Tests(unittest.TestCase):
    def test_directions_show_complements_draw_ties_and_separate_reference(self):
        markets = ("2.5_UST", "KG_VAR", "MS1", "MS2")
        table = [(event, "23:00", "UCL", "Home", "Away", market, model, value)
                 for event, model, values in (
                     ("match", "PERFORMANCE-V1", (.4, .5, .3, .25)),
                     ("reference", None, (None,) * 4),
                     ("missing", None, (None,) * 4))
                 for market, value in zip(markets, values, strict=True)]
        references = {"reference": (dict(zip(markets, (.7, .2, .6, .15), strict=True)), 50)}
        with TemporaryDirectory() as work:
            path = Path(work) / "directions.csv"
            write_directions(path, table, references, {"reference": "away:form"})
            with path.open(newline="") as source:
                rows = {(row["event"], row["group"]): row for row in csv.DictReader(source)}
        self.assertEqual("ALT", rows["match", "2.5 GOL"]["direction"])
        self.assertEqual("VAR / YOK", rows["match", "KG"]["direction"])
        self.assertEqual("X", rows["match", "1X2"]["direction"])
        self.assertAlmostEqual(15, float(rows["match", "1X2"]["margin_pp"]))
        self.assertEqual("LIG_REFERANSI_MACA_OZEL_DEGIL", rows["reference", "1X2"]["basis"])
        self.assertEqual("50", rows["reference", "1X2"]["reference_sample"])
        self.assertEqual("away:form", rows["reference", "1X2"]["missing_form"])
        self.assertEqual("", rows["missing", "1X2"]["probability"])

    def test_existing_seal_is_preserved(self):
        with TemporaryDirectory() as work:
            output = Path(work)
            seal = output / "seal.json"
            seal.write_bytes(b"original seal")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(["original", "settlements", str(output), "cache", "facts"])
            self.assertEqual(b"original seal", seal.read_bytes())

    def test_league_reference_excludes_scores_not_available_before_cutoff(self):
        cutoff = datetime(2026, 12, 5, tzinfo=timezone.utc)
        past = cutoff - timedelta(days=1)
        rows = [dict(competition="ger.2", score=(2, 1), finished=past, captured_at=past)
                for _ in range(29)]
        rows.append(dict(competition="ger.2", score=(0, 0), finished=past, captured_at=cutoff))
        self.assertEqual((None, 29), observed_league_reference(rows, "ger.2", cutoff))
        rows.append(dict(competition="ger.2", score=(0, 2), finished=past, captured_at=past))
        reference, count = observed_league_reference(rows, "ger.2", cutoff)
        self.assertEqual(30, count)
        self.assertEqual(29 / 30, reference["MS1"])
        self.assertEqual(1 / 30, reference["MS2"])


class DateRangeTests(unittest.TestCase):
    def test_default_and_explicit_inclusive_trt_dates(self):
        from datetime import date
        from ex_history_archive import utc
        from research.performance_v1_daily import target_days

        now = utc("2026-12-04T21:30:00Z")
        self.assertEqual(("2026-12-05", "2026-12-06"), target_days(now))
        self.assertEqual(("2026-12-08",), target_days(now, date(2026,12,8), date(2026,12,8)))
        self.assertEqual(("2026-12-06", "2026-12-07", "2026-12-08"),
                         target_days(now,date(2026,12,6),date(2026,12,8)))
        with self.assertRaises(ValueError):
            target_days(now,date(2026,12,4),date(2026,12,5))
