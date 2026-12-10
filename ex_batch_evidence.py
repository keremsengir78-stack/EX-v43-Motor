"""Replay trusted form requests once per historical event and link their uses."""

from collections import Counter
from functools import lru_cache
import hashlib
import inspect
import json
from pathlib import Path

from ex_history_archive import utc

from ex_espn_provider import ESPN_LEAGUES
from ex_source_agreement import verify_archived_score_pair

# A document enters these registries only after a source-lineage review.
# Observations are keyed by historical ESPN event ID, lineage by raw SHA-256.
APPROVED_FORM_OBSERVATIONS = {}
APPROVED_FORM_LINEAGES = {}


def batch_source_loader(load_source):
    """Reuse identical checked captures within one run, never across cutoffs."""
    failures = {}

    @lru_cache(maxsize=256)
    def replay(url, retrieved_at, sha256, size):
        try:
            return load_source({"url": url, "retrieved_at": retrieved_at,
                                "sha256": sha256, "size": size}, url)
        except (OSError, ValueError) as exc:
            failures.setdefault((url, sha256), {"url": url, "sha256": sha256, "reason": str(exc)})
            return exc

    def load(source, url):
        if source["url"] != url:
            raise ValueError("Requested URL differs from the evidence locator")
        result = replay(url, source["retrieved_at"], source["sha256"], source["size"])
        if isinstance(result, Exception):
            raise result
        return result

    load.failures = failures
    return load


def prior_form_reviews(archive):
    """Index event receipts from checksum-verified restored forecast artifacts."""
    reviews = {}
    if archive:
        for path in sorted(archive.glob("*/forecasts/form-evidence-batch.json")):
            for row in json.loads(path.read_bytes()).get("events", []):
                receipt = row.get("review_receipt")
                if receipt:
                    reviews.setdefault(row["event_id"], []).append(receipt)
    for receipts in reviews.values():
        receipts.sort(key=lambda receipt: utc(receipt["checked_at"]))
    return reviews


def form_review_key(expected, pair, lineages):
    """Bind reuse to the exact decision inputs and reviewer implementation."""
    reviewed = []
    for row in pair:
        lineage = lineages.get(row["source"]["sha256"])
        if lineage is None:
            return None
        parser = lineage["parse_score"]
        code_file = inspect.getsourcefile(parser)
        if not code_file:
            return None
        try:
            parser_digest = hashlib.sha256(Path(code_file).read_bytes()).hexdigest()
        except OSError:
            return None
        reviewed.append({**{k: v for k, v in lineage.items() if k != "parse_score"},
                         "parser": (parser.__module__, parser.__qualname__, parser_digest)})
    validator_digest = hashlib.sha256(Path(inspect.getfile(verify_archived_score_pair)).read_bytes()).hexdigest()
    data = json.dumps([expected, pair, reviewed, validator_digest], sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def form_evidence_batch(daily, facts, cutoff, load_source, *, previous_reviews=None, de2_form_results=None, cup_form_results=None):
    uses = {}
    context_missing = Counter()
    context_by_fixture = {}
    for row in daily:
        fixture = row["fixture"]
        context = row.get("context_acceptance")
        for side, diagnostic in row["domestic_diagnostics"].items():
            for window, events in diagnostic.get("form_sample_event_ids", {}).items():
                for event in events:
                    if event:
                        uses.setdefault(event, []).append(
                            {"fixture": fixture["event_id"], "side": side, "window": window})
        if not context or context.get("status") != "CONTEXT_CROSS_VERIFIED":
            context_missing[fixture["league"]] += 1
            context_by_fixture[fixture["event_id"]] = {
                "status": "BLOCKED",
                "required_review": ["important_absences", "rotation", "published_at", "retrieved_at"],
                "teams": fixture["team_ids"],
                "missing_timed_workload_sides": [
                    side for side in fixture["team_ids"]
                    if not row.get("observed_inputs", {}).get("workload", {}).get(side, {}).get("completion_observations")
                ],
            }
    by_event = {r["event_id"]: r for r in facts if r["event_id"] in uses}
    from ex_leagues import CUP_HISTORY_SLUGS

    leagues = {slug: league for league, slug in (ESPN_LEAGUES | CUP_HISTORY_SLUGS).items()}
    evidence = []
    counts = Counter(reused=0, newly_accepted=0, reexamined=0, awaiting_external=0)
    previous_reviews = previous_reviews or {}
    for event, linked in sorted(uses.items()):
        fact = by_event.get(event)
        league = leagues.get(fact["competition"]) if fact else None
        status = "BLOCKED"
        independent_sources = 0
        receipt = None
        if not league:
            issues = ["form:provider_identity_unavailable"]
        elif event in (cup_form_results or {}):
            _, proof, _ = cup_form_results[event]
            review = proof["review"]
            status, issues = review["status"], review["issues"]
            independent_sources = review["independent_sources_confirmed"]
            receipt = proof["receipt"]
            counts["reused" if proof["reused"] else "newly_accepted"] += 1
        elif event not in APPROVED_FORM_OBSERVATIONS:
            issues = ["form:reviewed_independent_pair_missing"]
        else:
            expected = {"fixture_id": event, "league": league,
                        "home_team": fact["teams"]["home"], "away_team": fact["teams"]["away"],
                        "kickoff_at": fact["kickoff"].isoformat().replace("+00:00", "Z"),
                        "home_goals": fact["score"][0], "away_goals": fact["score"][1]}
            pair = APPROVED_FORM_OBSERVATIONS[event]
            key = form_review_key(expected, pair, APPROVED_FORM_LINEAGES)
            prior = previous_reviews.get(event, [])
            receipt = next((row for row in prior if key and row["key"] == key
                            and utc(row["checked_at"]) <= cutoff
                            and row["review"]["status"] == "CROSS_VERIFIED_INPUT"
                            and row["review"]["agreed_fixture"] ==
                            {k: v for k, v in expected.items() if k != "league"}), None)
            if receipt:
                review = receipt["review"]
                counts["reused"] += 1
            else:
                counts["reexamined"] += bool(prior)
                review = verify_archived_score_pair(pair, expected, cutoff.isoformat().replace("+00:00", "Z"),
                                                   load_source, APPROVED_FORM_LINEAGES)
                if review["status"] == "CROSS_VERIFIED_INPUT":
                    counts["newly_accepted"] += 1
                    if key:
                        receipt = {"key": key, "checked_at": cutoff.isoformat(), "review": review,
                                   "observations": pair}
            status, issues = review["status"], review["issues"]
            independent_sources = review["independent_sources_confirmed"]
        accepted = (de2_form_results or {}).get(event) if league == "de.2" else None
        form_proof = None
        if status != "CROSS_VERIFIED_INPUT" and accepted:
            observed, proof = accepted
            if (observed < cutoff and proof["league"] == league
                    and utc(proof["kickoff"]) == fact["kickoff"] and proof["teams"] == fact["teams"]
                    and tuple(proof["score"]) == tuple(fact["score"])):
                status, issues, form_proof = "DE2_DFB_ESPN_FORM_ACCEPTED", [], proof
        if status not in {"CROSS_VERIFIED_INPUT", "DE2_DFB_ESPN_FORM_ACCEPTED"}:
            counts["awaiting_external"] += 1
        evidence.append({"event_id": event, "league": league, "status": status, "issues": issues,
                         "independent_sources_confirmed": independent_sources, "uses": linked,
                         "review_receipt": receipt, "de2_form_proof": form_proof,
                         "awaiting": None if status in {"CROSS_VERIFIED_INPUT", "DE2_DFB_ESPN_FORM_ACCEPTED"} else {
                             "required": "reviewed independent raw score pair with kickoff and producer lineage",
                             "sources": [row["source"]["url"] for row in APPROVED_FORM_OBSERVATIONS.get(event, [])],
                         }})
    return {"incremental_review_counts": dict(counts),
            "research_form_admission_B": {"status": "AWAITING_DOCUMENTED_PRIMARY_ARCHIVE",
                                          "protocol": "88b6c7d8", "common_matches": 0, "B_only_matches": 0},
            "unique_form_events": len(evidence), "form_window_uses": sum(map(len, uses.values())),
            "accepted_independent_events": sum(r["status"] == "CROSS_VERIFIED_INPUT" for r in evidence),
            "accepted_de2_dfb_espn_events": sum(r["status"] == "DE2_DFB_ESPN_FORM_ACCEPTED" for r in evidence),
            "missing_bilateral_context_by_league": dict(context_missing),
            "context_gaps_by_fixture": context_by_fixture, "events": evidence}
