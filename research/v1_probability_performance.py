"""Measure original V1 probabilities separately from playable selections."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from ex_calibrator_registry import probability
from ex_evidence_store import artifact_base_name
from ex_historical_features import market_labels
from ex_history_archive import utc
from ex_performance_v1 import CANDIDATE, KEYS
from research.official_result_candidate import RULE_VERSION, admit, dfb_results, identity
from research.performance_v1_approval import SETTINGS
from research.prematch_evidence_review import sealed_file
from run_ex_prospective_pipeline import archive_history


def original_predictions(store, cohort):
    """Recover original probabilities from the checksum-indexed forecast receipts."""
    predictions = {}
    for index in sorted((store / "records/prematch-and-research").glob("*.json")):
        record = json.loads(index.read_bytes())
        receipt = record["receipt"]
        if str(receipt["id"]) != index.stem or artifact_base_name(receipt["name"]) != "ex-prospective-forecasts":
            raise ValueError(f"Forecast receipt does not match archive index: {index.name}")
        seal = utc(receipt["created_at"])
        for filename in ("daily-analysis.json", "forecasts/daily-analysis.json"):
            digest = record["files"].get(filename)
            if not digest:
                continue
            raw = (store / "objects" / digest[:2] / digest).read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"Forecast checksum mismatch: {index.name}")
            for row in json.loads(raw):
                fixture = row["fixture"]
                event = fixture["event_id"]
                v1 = row.get("performance_v1") or {}
                if event not in cohort or CANDIDATE not in v1 or tuple(v1.get("settings") or ()) != SETTINGS:
                    continue
                kickoff = utc(fixture["kickoff_at"])
                if not utc(row["as_of"]) <= seal < kickoff:
                    continue
                if identity({"league":fixture["league"],"teams":fixture["team_ids"],
                             "kickoff_at":fixture["kickoff_at"]}) != identity(cohort[event]):
                    raise ValueError(f"Prediction identity conflict: {event}")
                probabilities = {m:v1[CANDIDATE][k] for m,k in KEYS.items()}
                if not all(probability(p) for p in probabilities.values()):
                    continue
                item = dict(probabilities=probabilities, sealed_at=seal.isoformat(), artifact_id=index.stem,
                            original_league_reference=v1.get("league_reference"))
                old = predictions.get(event)
                if old and utc(old["sealed_at"]) == seal and old["probabilities"] != probabilities:
                    raise ValueError(f"Prediction conflict at same seal: {event}")
                if not old or (seal, index.stem) < (utc(old["sealed_at"]), old["artifact_id"]):
                    predictions[event] = item
    return predictions


def evaluate(matches, predictions, results):
    """Count each original event and market once; prices never enter scoring."""
    cohort = {}
    for match in matches:
        event = match["event"]
        prior = cohort.setdefault(event, match)
        if identity(prior) != identity(match):
            raise ValueError(f"Conflicting cohort identity: {event}")
    values = {market:[] for market in KEYS}
    measured = []
    for event in sorted(cohort):
        forecast, score = predictions.get(event), results.get(event)
        if not forecast or score is None:
            continue
        labels = market_labels(*score)
        measured.append(dict(event=event,score=score,**forecast))
        for market in KEYS:
            values[market].append((forecast["probabilities"][market],labels[market]))
    metrics = {}
    for market, pairs in values.items():
        high = [y for p,y in pairs if p > .70]
        def loss(p, y):
            safe = max(1e-15, min(1-1e-15, p))
            return -math.log(safe if y else 1-safe)
        metrics[market] = dict(n=len(pairs), brier=mean((p-y)**2 for p,y in pairs) if pairs else None,
            log_loss=mean(loss(p,y) for p,y in pairs) if pairs else None,
            over_70_verified=len(high), over_70_realized=sum(high),
            sealed_league_reference_pairs=sum(
                probability((x["original_league_reference"] or {}).get(market)) for x in measured))
    return dict(matches=measured, markets=metrics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("candidate_review", type=Path)
    parser.add_argument("dfb_package", type=Path)
    parser.add_argument("settlements", type=Path)
    args = parser.parse_args()
    cutoff = datetime.now(timezone.utc)
    review = sealed_file(args.candidate_review, "report.json")
    if review["rule"] != RULE_VERSION:
        raise ValueError("Unsupported result candidate rule")
    candidates = [x for x in review["verdicts"] if x["status"] == "ACCEPTED_OFFICIAL_RESEARCH_ONLY"]
    cohort = {x["event"]: {**x["official"],"event":x["event"]} for x in candidates}
    provider = {x["event"]:x["provider_observations"] for x in candidates}
    meta = json.loads((args.dfb_package / "report.json").read_bytes())["sources"]["dfb13.html"]
    official = list(dfb_results((args.dfb_package / "dfb13.html").read_bytes(), meta, cutoff))
    checked = admit(list(cohort.values()), official, provider)
    scores = {x["event"]:x["official"]["score"] for x in checked
              if x["status"] == "ACCEPTED_OFFICIAL_RESEARCH_ONLY"}
    verified = {}
    archive_history(args.settlements, [], cutoff, verified_outcomes=verified, conflicts=set())
    standard = {}
    for event, x in cohort.items():
        if event in verified:
            outcome = verified[event][1]
            if identity({**outcome,"kickoff_at":outcome["kickoff"]}) != identity(x):
                scores.pop(event, None)
                continue
            standard[event] = tuple(outcome["score"])
            if event in scores and standard[event] != tuple(scores[event]):
                scores.pop(event)
    predictions = original_predictions(args.store, cohort)
    print(json.dumps(dict(model=CANDIDATE, settings=SETTINGS, candidate_rule=RULE_VERSION,
                          standard=evaluate(cohort.values(),predictions,standard),
                          candidate=evaluate(cohort.values(),predictions,scores)),indent=2))


if __name__ == "__main__":
    main()
