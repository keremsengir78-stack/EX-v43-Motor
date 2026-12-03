"""Replay trusted form requests once per historical event and link their uses."""

from collections import Counter
from functools import lru_cache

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


def form_evidence_batch(daily, facts, cutoff, load_source):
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
    leagues = {slug: league for league, slug in ESPN_LEAGUES.items()}
    evidence = []
    for event, linked in sorted(uses.items()):
        fact = by_event.get(event)
        league = leagues.get(fact["competition"]) if fact else None
        status = "BLOCKED"
        independent_sources = 0
        if not league:
            issues = ["form:provider_identity_unavailable"]
        elif event not in APPROVED_FORM_OBSERVATIONS:
            issues = ["form:reviewed_independent_pair_missing"]
        else:
            expected = {"fixture_id": event, "league": league,
                        "home_team": fact["teams"]["home"], "away_team": fact["teams"]["away"],
                        "kickoff_at": fact["kickoff"].isoformat().replace("+00:00", "Z"),
                        "home_goals": fact["score"][0], "away_goals": fact["score"][1]}
            review = verify_archived_score_pair(APPROVED_FORM_OBSERVATIONS[event], expected,
                                               cutoff.isoformat().replace("+00:00", "Z"),
                                               load_source, APPROVED_FORM_LINEAGES)
            status, issues = review["status"], review["issues"]
            independent_sources = review["independent_sources_confirmed"]
        evidence.append({"event_id": event, "league": league, "status": status, "issues": issues,
                         "independent_sources_confirmed": independent_sources, "uses": linked})
    return {"unique_form_events": len(evidence), "form_window_uses": sum(map(len, uses.values())),
            "accepted_independent_events": sum(r["status"] == "CROSS_VERIFIED_INPUT" for r in evidence),
            "missing_bilateral_context_by_league": dict(context_missing),
            "context_gaps_by_fixture": context_by_fixture, "events": evidence}
