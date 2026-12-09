"""Use reviewed, event-scoped club form when the standard research source is empty."""

from functools import lru_cache
import hashlib
import json
from pathlib import Path

from ex_history_archive import utc

PACKAGE = Path(__file__).resolve().parent / "records/batch-analysis/ex-form-06-08-12-20261209"


@lru_cache(maxsize=1)
def reviewed_package():
    raw = (PACKAGE / "report.json").read_bytes()
    seal = json.loads((PACKAGE / "seal.json").read_bytes())
    if hashlib.sha256(raw).hexdigest() != seal["sha256"]["report.json"]:
        raise ValueError("Club form package integrity check failed")
    return json.loads(raw), utc(seal["sealed_at"]), seal["sha256"]["report.json"]


def club_form_research(fixture, as_of):
    if fixture.get("event_id") != "401915282" or fixture.get("league") != "UCL":
        return None
    report, seal, digest = reviewed_package()
    candidate = report["ucl"]
    if (any(fixture.get(key) != value for key, value in candidate["identity"].items()
            if key != "kickoff_at")
            or utc(fixture["kickoff_at"]) != utc(candidate["identity"]["kickoff_at"])
            or not seal < as_of < utc(fixture["kickoff_at"])):
        return None
    return {"scope": "RESEARCH_ONLY", "model": "CLUB_ARCHIVE_POISSON",
            "input_sha256": digest, "accepted_at": seal.isoformat(),
            "probabilities": candidate["probabilities"],
            "form_counts": {side: info["counts"] for side, info in candidate["form"].items()}}
