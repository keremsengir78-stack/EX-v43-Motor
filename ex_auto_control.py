"""EX v4.3 deterministic Tur-2 and Auto-Control.

Recomputation checks arithmetic reproducibility; it is NOT a second data source.
"""
import hashlib
import json
import math

from ex_decision import assess_market_value, ex_g_from_evidence, weighted_evidence
from ex_history_archive import utc

MARKET_KEYS=("2.5_UST","KG_VAR","MS1","MSX","MS2")

def snapshot(data):
    raw=json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def auto_control(match, ingestion=None, *, pup_requested=None, fixture_evidence=None, context_evidence=None, require_odds=True, market_evidence=None, quote=None):
    issues=[]
    if not isinstance(match,dict):
        return {"status":"BLOCKED","issues":["match:invalid"],"ex_final_allowed":False}
    if match.get("recompute_consistent") is not True:
        issues.append("tur2:production_recompute_unavailable"
                      if match.get("production_recompute_available") is False else "tur2:recompute_mismatch")
    if match.get("status")!="BASELINE_ONLY" or match.get("full_historical_windows") is False:
        issues.append("historical_samples:incomplete")
    for gate in (("fixture_lock","odds_lock") if require_odds else ("fixture_lock",)):
        if not isinstance(match.get(gate),dict) or match[gate].get("status")!="VERIFIED_INPUT":
            issues.append(gate+":blocked")
    if (match.get("market") in MARKET_KEYS and
            (match.get("odds_lock") or {}).get("decision") == "PASS_ODDS_1_19_OR_LOWER"):
        issues.append("odds_lock:pass_1_19_or_lower")
    market=match.get("market_baselines_pct")
    if not isinstance(market,dict) or any(k not in market for k in MARKET_KEYS):
        issues.append("market_baselines:missing")
    else:
        values=[market[k] for k in MARKET_KEYS]
        if any(not isinstance(v,(float,int)) or isinstance(v,bool) or (not 0<=v<=100 or not math.isfinite(float(v))) for v in values):
            issues.append("market_baselines:invalid")
        elif abs(sum(market[k] for k in ("MS1","MSX","MS2"))-100)>0.1:
            issues.append("match_result_probabilities:sum_mismatch")
    if not isinstance(ingestion,dict) or ingestion.get("status") != "INGESTED_CROSS_VERIFIED":
        issues.append("ingestion:blocked")
    source_count = (ingestion or {}).get("independent_sources_confirmed") if isinstance(ingestion, dict) else None
    de2_fixture_pair = (isinstance(ingestion, dict) and match.get("league") == "de.2"
                        and ingestion.get("status") == "INGESTED_CROSS_VERIFIED"
                        and ingestion.get("scope") == "DE2_DFB_ESPN_LIVE_FIXTURE"
                        and match.get("live_evidence_window") is True
                        and isinstance(fixture_evidence, dict)
                        and fixture_evidence.get("status") == "FIXTURE_CROSS_VERIFIED")
    if not de2_fixture_pair and (type(source_count) is not int or source_count < 2):
        issues.append("second_source:unverified")
    if fixture_evidence is not None and fixture_evidence.get("status") != "FIXTURE_CROSS_VERIFIED":
        issues.append("fixture_sources:unverified")
    if match.get("live_evidence_window") is False:
        issues.append("live_evidence:48h_pending")
    as_of = match.get("as_of")
    selection = match.get("market")
    ex_g = ex_g_from_evidence(selection, weighted_evidence(market_evidence, as_of),
                              competition=match.get("league"), as_of=as_of)
    ex_d = None
    if ex_g["status"] != "EX_G_AVAILABLE":
        issues.append("exg:uncalibrated")
    else:
        if ex_g["probability"] < .70:
            issues.append("exg:below_70_percent")
        if match.get("full_historical_windows") is not True:
            issues.append("historical_samples:full_windows_required")
        if (not isinstance(fixture_evidence, dict)
                or fixture_evidence.get("status") != "FIXTURE_CROSS_VERIFIED"):
            issues.append("fixture_sources:unverified")
        value = assess_market_value(selection, ex_g, quote, as_of)
        if (not require_odds or value["odds_lock"]["status"] != "VERIFIED_INPUT"
                or value["odds_lock"] != match.get("odds_lock")
                or ("live_evidence_starts_at" in match
                    and utc(quote["observed_at"]) < utc(match["live_evidence_starts_at"]))):
            issues.append("odds_lock:blocked")
        else:
            ex_d = value["ex_d"]
            if ex_d is None or ex_d <= 0:
                issues.append("odds_lock:non_positive_ex_d")
    if not isinstance(context_evidence, dict) or context_evidence.get("status") != "CONTEXT_CROSS_VERIFIED":
        issues.append("context:unverified")
    if pup_requested is not False:
        issues.append("pup:unverified")
    try:
        digest=snapshot(match)
    except (ValueError,TypeError,OverflowError):
        issues.append("snapshot:invalid")
        digest=None
    passed_price = "odds_lock:pass_1_19_or_lower" in issues and (match.get("odds_lock") or {}).get("status") == "VERIFIED_INPUT"
    allowed = not issues
    return {"status": "PASS" if passed_price else "FINAL" if allowed else "BLOCKED",
            "issues": list(dict.fromkeys(issues)), "snapshot_sha256": digest,
            "ex_g": ex_g, "ex_d": ex_d, "ex_final_allowed": allowed}
