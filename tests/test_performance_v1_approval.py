from datetime import timedelta
import datetime as dt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ex_history_archive import utc
from ex_performance_v1 import CANDIDATE
from research.performance_v1_approval import (
    SETTINGS, calibrate_market, paired_outcomes, sealed_predictions, selection, training_coefficients,
)


class ApprovalTests(unittest.TestCase):
    market = "2.5_UST"

    def test_frozen_calibration_and_price_gates(self):
        def samples(start, count, prefix):
            rows = []
            for index in range(count):
                day = (start + dt.timedelta(days=index)).isoformat()
                hit = index % 2
                rows.append(dict(fixture_id=f"{prefix}{index}", market=self.market,
                                 competition="en.1", weighted_score=float(hit),
                                 reference_probability=.75, outcome=hit,
                                 predicted_at=day+"T10:00:00Z", kickoff_at=day+"T14:00:00Z",
                                 settled_at=day+"T18:00:00Z"))
            return rows

        train = samples(dt.date(2026, 1, 1), 120, "early")
        test = samples(dt.date(2026, 6, 1), 120, "late")
        entry = dict(market=self.market, model_version=CANDIDATE, settings=SETTINGS, id="controlled",
                     frozen_at="2026-05-15T00:00:00Z", approved_at="2026-10-12T00:00:00Z",
                     independent_review="https://example.org/review", competitions=["en.1"],
                     coefficients=training_coefficients(train))
        now = utc("2026-12-04T14:00:00Z")
        report, approval = calibrate_market(train + test, self.market, entry, now)
        self.assertEqual("APPROVED", report["status"])
        self.assertEqual(120, report["independent_examples"])
        self.assertEqual(60, report["comparison"]["v1"]["high_group"]["hits"])
        self.assertIsNone(calibrate_market(train+test[:99], self.market, entry, now)[1])
        self.assertIsNone(calibrate_market(train+test, self.market, {**entry,"independent_review":""}, now)[1])
        poor = [{**r, "reference_probability":r["outcome"]} for r in test]
        self.assertIsNone(calibrate_market(train+poor, self.market, entry, now)[1])

        row = dict(event_id="901", league="en.1", teams={"home":"1","away":"2"},
                   kickoff="2026-12-05T14:00:00Z", kickoff_trt="2026-12-05T17:00:00+03:00",
                   names={"home":"Home","away":"Away"})
        fixture = dict(row=row, fixture_status="ESPN_IDENTITY_RECHECKED", live_window=True,
                       official_fixture={"status":"FIXTURE_CROSS_VERIFIED"})
        item = dict(model="PERFORMANCE-V1", probability=1.,
                    decision={"status":"BLOCKED","issues":["exg:uncalibrated"]},
                    research_publication={"status":"PUBLISHABLE_RESEARCH"},
                    odds=[dict(market=self.market, bookmaker="Controlled", decimal_odds=1.80,
                               source="controlled exact market", observed_at="2026-12-04T13:00:00Z")])
        pred = dict(teams=row["teams"],competition=row["league"],kickoff_at=row["kickoff"],
                    weighted_score=1.,sealed_at="2026-12-04T12:00:00Z")
        approved = selection(fixture,self.market,item,pred,approval,now)
        self.assertEqual("V1_APPROVED_SELECTION", approved["status"])
        self.assertGreater(approved["calibrated_probability"],approved["break_even"])
        for probability, passes in ((.69999, False), (.70, True), (.70001, True)):
            with self.subTest(probability=probability), patch(
                    "research.performance_v1_approval.mapping", return_value=probability):
                self.assertEqual(passes, selection(fixture, self.market, item, pred, approval, now) is not None)
        for price, passes in ((1.24, False), (1.25, False), (1.26, True)):
            with self.subTest(price=price), patch("research.performance_v1_approval.mapping", return_value=.8):
                priced = {**item, "odds": [{**item["odds"][0], "decimal_odds": price}]}
                self.assertEqual(passes, selection(fixture, self.market, priced, pred, approval, now) is not None)
        self.assertIsNone(selection(fixture,self.market,item,pred,None,now))
        self.assertIsNone(selection(fixture,self.market,{**item,"odds":[]},pred,approval,now))
        self.assertIsNone(selection(fixture,self.market,{**item,"odds":[{**item["odds"][0],
                          "decimal_odds":1.19}]},pred,approval,now))
        self.assertIsNone(selection(fixture,self.market,{**item,"model":"Saha-5"},pred,approval,now))
        self.assertIsNone(selection(fixture,self.market,{**item,"decision":{"status":"BLOCKED",
                          "issues":["context:unverified"]}},pred,approval,now))

    def test_sealed_archive_dedup_skips_saha5_and_rejects_wrong_settlement_identity(self):
        stamp = "2026-12-04T12:00:00Z"
        kickoff = "2026-12-04T15:00:00Z"
        fixture = dict(event_id="1", kickoff=kickoff, observed_at=stamp, teams={"home":"2","away":"3"},
                       league="en.1",performance_v1={self.market:.7},league_reference={self.market:.5})
        pack = dict(kind="PROSPECTIVE_RESEARCH", model=CANDIDATE, settings=SETTINGS, cutoff=stamp,
                    sealed_at=stamp, fixtures=[fixture,fixture,{**fixture,"event_id":"2",
                                          "performance_v1":None,"displayed_model":"Saha-5"}])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"report.json").write_text("{}")
            (root/"seal.json").write_text('{"sealed_at":"'+stamp+'"}')
            now = utc("2026-12-05T00:00:00Z")
            with patch("research.prematch_evidence_review.sealed_file", return_value=pack):
                preds = sealed_predictions(root,[root],now)
            self.assertEqual([("1",self.market)],list(preds))
        settled = utc("2026-12-04T20:00:00Z")
        res = dict(league="en.1",teams=fixture["teams"],kickoff=kickoff,score=[2,1],
                   labels={self.market:1},settled_at=settled.isoformat())
        self.assertEqual(1,len(paired_outcomes(preds,{"1":(settled,res,None)},now)))
        self.assertEqual([],paired_outcomes(preds,{"1":(settled,{**res,"teams":{"home":"3","away":"2"}},None)},now))

    def test_frozen_training_can_be_replayed_without_the_original_feed(self):
        from research.performance_v1_approval import FROZEN, calibrate_market

        for market, entry in FROZEN.items():
            with self.subTest(market=market):
                cutoff = utc(entry["frozen_at"]) + timedelta(minutes=1)
                result, approved = calibrate_market([], market, entry, cutoff)
                self.assertEqual("INDEPENDENT_SAMPLE_INSUFFICIENT", result["status"])
                self.assertEqual(30, result["frozen_training_examples"])
                self.assertEqual(0, result["independent_examples"])
                self.assertIsNone(approved)
