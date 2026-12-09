"""Prospective PERFORMANCE-V1 calibration and selection, separate from EX FINAL."""
from collections import Counter, defaultdict
from datetime import timedelta
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

from ex_calibration_audit import audit_predictions
from ex_calibrator_registry import mapping, probability, validate_registration
from ex_decision import assess_market_value
from ex_history_archive import utc
from ex_price_feeds import best_quote
from ex_historical_features import market_labels
from ex_model_challengers import fit_offset
from ex_out_of_sample_audit import audit_out_of_sample
from ex_performance_v1 import CANDIDATE, KEYS
from ex_production_calibration_samples import whole_second
from run_ex_prospective_pipeline import archive_history

SETTINGS = (0.0, 0.5, 0.0, 1.0)
TRT = ZoneInfo("Europe/Istanbul")
# Code-reviewed and market-scoped. Runtime inputs cannot approve a calibration.
APPROVED = {}
FROZEN = json.loads((Path(__file__).resolve().parents[1] / "config" /
                     "ex_v1_frozen_calibration.json").read_bytes())


def sealed_predictions(primary, additions, as_of):
    """Read only the original batch and explicitly additive V1 forecasts."""
    from research.prematch_evidence_review import digest, sealed_file

    reference = sealed_file(primary, "report.json")
    if (reference.get("kind") != "PROSPECTIVE_RESEARCH" or reference.get("model") != CANDIDATE
            or tuple(reference.get("settings") or ()) != SETTINGS):
        raise ValueError("Incompatible primary V1 archive")
    primary_digest = digest((primary / "report.json").read_bytes())
    chosen = {}
    for path in dict.fromkeys([primary, *additions]):
        pack = reference if path == primary else sealed_file(path, "report.json")
        if path != primary and (
                tuple(pack["settings"]) != SETTINGS or
                (pack["kind"] == "PROSPECTIVE_RESEARCH_FORM_DELTA" and pack.get("base_sha256") != primary_digest)
                or (pack["kind"] == "PROSPECTIVE_RESEARCH" and pack.get("model") != CANDIDATE)
                or pack["kind"] not in {"PROSPECTIVE_RESEARCH_FORM_DELTA", "PROSPECTIVE_RESEARCH"}):
            raise ValueError("Incompatible V1 addition")
        seal = utc(pack["sealed_at"])
        if not utc(pack["cutoff"]) <= seal < as_of:
            continue
        verified_seal = json.loads((path / "seal.json").read_bytes())
        if utc(verified_seal["sealed_at"]) != seal:
            raise ValueError("Prediction receipt and seal disagree")
        for fixture in pack["fixtures"]:
            addition = fixture.get("coverage_update") or {}
            values = (fixture.get("performance_v1") if pack["kind"] == "PROSPECTIVE_RESEARCH" else
                      addition.get("markets") if addition.get("model") == "PERFORMANCE-V1" else None)
            kickoff, seen = utc(fixture["kickoff"]), utc(fixture["observed_at"])
            if not values or not seen <= seal < kickoff:
                continue
            for market, value in values.items():
                if market not in KEYS or not probability(value):
                    continue
                key = fixture["event_id"], market
                item = dict(fixture_id=key[0], market=market, competition=fixture["league"],
                            teams=fixture["teams"], kickoff_at=kickoff.isoformat(),
                            sealed_at=seal.isoformat(), weighted_score=value,
                            reference_probability=(fixture.get("league_reference") or {}).get(market))
                prior = chosen.get(key)
                if prior and any(prior[k] != item[k] for k in ("competition", "teams", "kickoff_at")):
                    raise ValueError(f"Conflicting V1 fixture identity {key}")
                if prior and prior["sealed_at"] == item["sealed_at"] and prior != item:
                    raise ValueError(f"Conflicting V1 score at identical seal {key}")
                if not prior or seal < utc(prior["sealed_at"]):
                    chosen[key] = item
    return chosen


def paired_outcomes(predictions, verified, as_of):
    joined = []
    for (event, market), pred in predictions.items():
        entry = verified.get(event)
        if entry is None:
            continue
        available, result, _ = entry
        kickoff, sealed = utc(pred["kickoff_at"]), utc(pred["sealed_at"])
        if (result["league"] != pred["competition"] or result["teams"] != pred["teams"]
                or utc(result["kickoff"]) != kickoff
                or not sealed < kickoff < utc(result["settled_at"]) <= available < as_of):
            continue
        times = whole_second(sealed), kickoff, whole_second(available)
        if not times[0] < times[1] < times[2] < as_of or kickoff.microsecond:
            continue
        label = market_labels(*result["score"])[market]
        if label != result["labels"][market]:
            continue
        joined.append({**pred, "outcome": label, **{
            k: v.strftime("%Y-%m-%dT%H:%M:%SZ") for k, v in zip(
                ("predicted_at", "kickoff_at", "settled_at"), times, strict=True)}})
    return joined


def training_coefficients(rows):
    if len(rows) < 30 or {r["outcome"] for r in rows} != {0, 1}:
        return None
    params = fit_offset([(0., r["outcome"], (1., r["weighted_score"])) for r in rows], 2)
    return params if params[1] > 0 else None


def high_group(records):
    selected = [r["outcome"] for r in records if r["probability"] >= .70]
    n, hits = len(selected), sum(selected)
    if not n:
        return dict(candidates=0, hits=0, rate=None, wilson_95=None)
    rate, z = hits / n, 1.959963984540054
    denominator = 1 + z*z/n
    center = (rate + z*z/(2*n))/denominator
    width = z*math.sqrt(rate*(1-rate)/n + z*z/(4*n*n))/denominator
    return dict(candidates=n, hits=hits, rate=rate,
                wilson_95=[max(0., center-width), min(1., center+width)])


def completed_weeks(rows, cutoff):
    monday = cutoff.astimezone(TRT).date()
    monday -= timedelta(days=monday.weekday())
    days = [utc(r["kickoff_at"]).astimezone(TRT).date() for r in rows]
    return len({d.isocalendar()[:2] for d in days if d < monday})


def calibrate_market(rows, market, entry, as_of):
    """Rebuild the independent test from verified prospective results."""
    paired = [r for r in rows if probability(r["reference_probability"])]
    report = dict(verified_examples=len(rows), paired_examples=len(paired),
                  paired_training_gap=max(0, 30-len(paired)), independent_examples=0,
                  completed_test_weeks=0, test_example_gap=100, test_week_gap=8,
                  status="NO_FROZEN_CANDIDATE", comparison=None)
    if entry is None:
        train = sorted(paired, key=lambda r:(r["kickoff_at"],r["fixture_id"]))
        coefficients = training_coefficients(train)
        if coefficients:
            report["freeze_proposal"] = {
                "market": market, "model_version": CANDIDATE, "settings": SETTINGS,
                "frozen_at": whole_second(as_of).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "competitions": sorted({r["competition"] for r in train}),
                "coefficients": coefficients,
            }
        return report, None
    frozen = utc(entry["frozen_at"])
    scope = set(entry["competitions"])
    ordered = sorted((r for r in paired if r["competition"] in scope),
                     key=lambda r:(r["kickoff_at"],r["fixture_id"]))
    stored_training = entry.get("training_rows")
    train = ([r for r in ordered if utc(r["settled_at"]) < frozen]
             if stored_training is None else stored_training)
    if (len({r["fixture_id"] for r in train}) != len(train)
            or any(r["market"] != market or r["competition"] not in scope
                   or not probability(r["reference_probability"])
                   or not utc(r["predicted_at"]) < utc(r["kickoff_at"]) < utc(r["settled_at"]) < frozen
                   for r in train)):
        return {**report, "status": "FROZEN_TRAINING_MISMATCH_OR_INSUFFICIENT"}, None
    report["frozen_training_examples"] = len(train)
    params = training_coefficients(train)
    report["paired_training_gap"] = max(0, 30-len(train))
    if (params is None or tuple(entry.get("settings") or ()) != SETTINGS
            or any(abs(x-y)>1e-8 for x,y in zip(params, entry["coefficients"], strict=True))):
        return {**report, "status":"FROZEN_TRAINING_MISMATCH_OR_INSUFFICIENT"}, None
    approved_at = utc(entry["approved_at"]) if entry.get("approved_at") else as_of
    evaluation_cutoff = min(approved_at, as_of)
    training_ids = {r["fixture_id"] for r in train}
    test = [r for r in ordered if r["fixture_id"] not in training_ids
            and utc(r["predicted_at"]) > frozen and utc(r["settled_at"]) < evaluation_cutoff]
    n, weeks = len(test), completed_weeks(test,evaluation_cutoff)
    report.update(independent_examples=n, completed_test_weeks=weeks,
                  test_example_gap=max(0,100-n),test_week_gap=max(0,8-weeks))
    fit = [{**r,"probability":mapping(r["weighted_score"],*params)} for r in test]
    reference = [{**r,"probability":r["reference_probability"]} for r in test]
    cutoff = evaluation_cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")
    if test:
        report["comparison"] = {label: {**audit_predictions(records,market,cutoff,min_samples=30),
                                              "high_group":high_group(records)}
                                for label,records in (("v1",fit),("league",reference))}
    if n < 100 or weeks < 8:
        return {**report,"status":"INDEPENDENT_SAMPLE_INSUFFICIENT"},None
    if not entry.get("independent_review") or not entry.get("approved_at") or approved_at >= as_of:
        return {**report,"status":"INDEPENDENT_REVIEW_PENDING"},None
    start = entry["frozen_at"]
    train_records = [{**r,"probability":mapping(r["weighted_score"],*params)} for r in train]
    holdout = audit_out_of_sample([*train_records,*fit],market,start,cutoff,min_test=100)
    registration = {**entry,"holdout":holdout}
    if not validate_registration(registration,market,model_version=CANDIDATE):
        return {**report,"status":"QUALITY_OR_REGISTRATION_FAILED"},None
    return {**report,"status":"APPROVED"},registration


def selection(fixture, market, item, prediction, approval, as_of):
    """Evaluate an actual sealed score against current match and price evidence."""
    if not approval or not prediction or item.get("model") != "PERFORMANCE-V1":
        return None
    row = fixture["row"]
    kickoff = utc(row["kickoff"])
    decision = item["decision"]
    if (row["league"] not in approval["competitions"]
            or row["teams"] != prediction["teams"] or row["league"] != prediction["competition"]
            or kickoff != utc(prediction["kickoff_at"])
            or not utc(prediction["sealed_at"]) < as_of < kickoff
            or item["probability"] != prediction["weighted_score"]
            or fixture["fixture_status"] != "ESPN_IDENTITY_RECHECKED"
            or fixture["official_fixture"]["status"] != "FIXTURE_CROSS_VERIFIED"
            or not fixture["live_window"] or decision["status"] == "PASS"
            or "context:unverified" in decision["issues"]
            or item["research_publication"]["status"] != "PUBLISHABLE_RESEARCH"):
        return None
    p = mapping(prediction["weighted_score"],*approval["coefficients"])
    if p < .70:
        return None
    quote = best_quote(item["odds"], market, as_of.isoformat(), starts_at=kickoff-timedelta(hours=48))
    if quote is None or quote["decimal_odds"] <= 1.19:
        return None
    book, price = quote["bookmaker"], quote["decimal_odds"]
    value = assess_market_value(market, {"status":"EX_G_AVAILABLE","market":market,"probability":p},
                                quote, as_of.isoformat())
    if value["ex_d"] is None or value["ex_d"] <= 0:
        return None
    return dict(event_id=row["event_id"],match=row["names"], kickoff_trt=row["kickoff_trt"],
                market=market,status="V1_APPROVED_SELECTION",calibrated_probability=p,
                bookmaker=book,decimal_odds=price,break_even=value["bookmaker_implied_probability"],
                value=value["ex_d"],calibration_id=approval["id"])


def run(primary, additions, settlement_packs, fixtures, as_of):
    predictions = sealed_predictions(primary, additions, as_of)
    verified = {}
    archive_history(settlement_packs, [], as_of, verified_outcomes=verified, conflicts=set())
    rows = paired_outcomes(predictions, verified, as_of)
    by_market = defaultdict(list)
    coverage = defaultdict(Counter)
    paired_keys = {(r["fixture_id"], r["market"]) for r in rows}
    for key, pred in predictions.items():
        league = coverage[pred["competition"]]
        league["sealed_markets"] += 1
        if key in paired_keys:
            league["verified_markets"] += 1
        elif utc(pred["kickoff_at"]) + timedelta(minutes=90) > as_of:
            league["awaiting_full_time_markets"] += 1
        else:
            league["official_result_not_verified_markets"] += 1
    for row in rows:
        by_market[row["market"]].append(row)
    counts = Counter(m for _,m in predictions)
    selections, statuses = [], {}
    for market in KEYS:
        statuses[market], approval = calibrate_market(
            by_market[market], market, APPROVED.get(market) or FROZEN.get(market), as_of)
        eligible = [p for (event, m), p in predictions.items() if m == market and event in fixtures
                    and approval and p["competition"] in approval["competitions"]
                    and as_of < utc(p["kickoff_at"])]
        statuses[market]["selection_funnel"] = {
            "calibrated_high": sum(mapping(p["weighted_score"], *approval["coefficients"]) >= .70
                                   for p in eligible)
        }
        chosen = [s for event, f in fixtures.items()
                  if market in f["markets"] and (s := selection(
                      f,market,f["markets"][market],predictions.get((event,market)),approval,as_of))]
        raw_records = [{**r, "probability": r["weighted_score"]} for r in by_market[market]]
        statuses[market].update(eligible_prematch_examples=counts[market], approved_selections=len(chosen),
            raw_high_candidates=sum(key[1] == market and p["weighted_score"] >= .70
                                    for key, p in predictions.items()),
            verified_raw_high_group=high_group(raw_records))
        selections.extend(chosen)
    return dict(markets=statuses, selections=selections, sealed_match_count=len({e for e,_ in predictions}),
                settlement_by_league=coverage)
