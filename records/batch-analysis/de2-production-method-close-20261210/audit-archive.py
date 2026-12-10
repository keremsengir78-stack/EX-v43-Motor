"""Inventory existing forecast archive metadata without retrieving evidence."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from ex_context_evidence import APPROVED_CONTEXT_REVIEWS
from ex_history_archive import utc
from run_ex_prospective_pipeline import APPROVED_PREMATCH_REVIEWS, archive_history

repo, store, results, report = map(Path, sys.argv[1:5])
cutoff = utc(sys.argv[5])
base = repo / "records/batch-analysis"
decisions = base / "de2-component-policy-review-v01-20261210"
review = base / "de2-round15-review-packet-20261210"
prior_counts = json.loads((decisions / "counts.json").read_bytes())
prior_review = json.loads((review / "review-packet.json").read_bytes())
known = set(prior_review["fixtures"])
assert len(known) == 5 and prior_counts["markets"] == 20

def git(*args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

documents = {}
indexes = sorted((store / "records/prematch-and-research").glob("*.json"))
for index in indexes:
    pack = json.loads(index.read_bytes())
    for key, digest in pack["files"].items():
        if key in {"daily-analysis.json", "forecasts/daily-analysis.json"}:
            raw = (store / "objects" / digest[:2] / digest).read_bytes()
            assert sha256(raw).hexdigest() == digest
            documents.setdefault(digest, (raw, f"artifact:{index.stem}/{key}"))
app_ref = "4754b5a74ccc128126faaf8986a9d9d8f1383390"
evidence_ref = "010671ac900a269ee743d53b56f9f59cb4e9e210"
for ref in (app_ref, evidence_ref):
    for line in git("ls-tree", "-r", ref).decode().splitlines():
        meta, name = line.split("\t", 1)
        if name.endswith("/daily-analysis.json"):
            raw = git("cat-file", "blob", meta.split()[2])
            documents.setdefault(sha256(raw).hexdigest(), (raw, f"{'HEAD' if ref == app_ref else 'origin/ex-evidence-archive'}:{name}"))

rows = Counter()
historical, weather_rows = {}, []
for digest, (raw, source) in sorted(documents.items()):
    for row in json.loads(raw):
        fixture = row["fixture"]
        if fixture["league"] != "de.2" or fixture["event_id"] in known:
            continue
        kickoff = utc(fixture["kickoff_at"])
        at = utc(row["as_of"])
        if not at < min(kickoff, cutoff):
            continue
        event = fixture["event_id"]
        identity = (event, kickoff.isoformat(), fixture["team_ids"]["home"], fixture["team_ids"]["away"])
        block = historical.setdefault(identity, {"kickoff_elapsed_at_cutoff": kickoff < cutoff, "sources": []})
        block["sources"].append({"document": source, "sha256": digest, "decision_at": at.isoformat()})
        weather = (row.get("observed_inputs") or {}).get("prematch_weather_forecast")
        rows["without_weather_field" if weather is None else "weather_field_found"] += 1
        if weather is not None:
            weather_rows.append((event, source))

# A new lead would require full timestamp/provenance and model-input validation.
assert not weather_rows, weather_rows
official, conflicts = {}, set()
archive_history(results, [], cutoff, verified_outcomes=official, conflicts=conflicts)
for identity, detail in historical.items():
    event, kickoff, home, away = identity
    result = official.get(event)
    detail["official_normal_time_result"] = bool(result and event not in conflicts
        and result[1]["league"]=="de.2" and utc(result[1]["kickoff"])==utc(kickoff)
        and result[1]["teams"] == {"home": home, "away": away})
assert not ({("de.2", e) for e in known}&(APPROVED_PREMATCH_REVIEWS.keys()|APPROVED_CONTEXT_REVIEWS.keys()))
markets = {market: dict(weather_same_cutoff=0, common_test_samples=0, accepted_50=0, accepted_30=0,
                       accepted_20=0, new_production_seal=0, new_training_examples=0, exg=0, ex_final=0,
                       brier=None, log_loss=None, calibration=None, high_confidence_coverage=None,
                       high_confidence_realization=None) for market in ("2.5_UST", "KG_VAR", "MS1", "MS2")}
active = []
for event, item in prior_review["fixtures"].items():
    k = utc(item["fixture"]["kickoff_at"])
    active.append({"event":event,"kickoff":k.isoformat(),
                   "eligible_window": 0 < (k-cutoff).total_seconds() <= 48*3600,
                   "same_cutoff_weather":False,"issue_time_documented":False,
                   "weather_disposition":"REUSED_PREVIOUS_LATE_FOR_CUTOFF_EXCLUSION"})
dates=sorted({key[1][:10] for key in historical})
result = dict(cutoff_utc=cutoff.isoformat(), app_commit=app_ref, evidence_commit=evidence_ref,
              inventory_documents=len(documents), restored_forecast_indexes=len(indexes),
              distinct_other_de2_fixtures=len(historical), other_de2_kickoff_utc_dates=dates,
              other_de2_kickoff_elapsed_at_cutoff=sum(d["kickoff_elapsed_at_cutoff"] for d in historical.values()),
              other_de2_official_result_overlap=sum(d["official_normal_time_result"] for d in historical.values()),
              other_de2_row_counts=rows, other_de2_inventory=[
                  dict(event=k[0],kickoff=k[1],home=k[2],away=k[3],**v) for k,v in sorted(historical.items())],
              prior_five_weather_documents_reused=active, market_counts=markets, prior_comparison=prior_counts,
              day_run="NOT_TRIGGERED_NO_AUTHORIZED_INPUT", weekly_new_input="NO_NEW_PRODUCTION_SEAL",
              model_validation="INSUFFICIENT_DATA_NO_ESTIMATION")
report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
