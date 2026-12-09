"""Verify the approved DFB and ESPN raw package for historical de.2 form."""

from datetime import datetime, timezone
from functools import lru_cache
import gzip
from pathlib import Path

from ex_history_archive import utc
from research.de2_form_pilot import PILOT_TEAMS, decide, load_accepted_pilot, sealed_report
from research.official_result_candidate import dfb_results

POLICY = "DE2_DFB_ESPN_FORM_V1"
ARCHIVES = Path(__file__).resolve().parent / "records" / "batch-analysis"


@lru_cache(maxsize=1)
def approved_results():
    """Replay both raw sources, retaining the later acquisition time."""
    espn = ARCHIVES / "de2-dfb-espn-form-pilot-20261208"
    dfb = ARCHIVES / "ex-final-form-dfb-replay-20261208"
    report, _ = load_accepted_pilot(espn)
    _, manifest = sealed_report(dfb)
    if manifest["report.json"] != report["input_seals"]["dfb"]:
        raise ValueError("DFB archive differs from the reviewed package")
    cutoff = datetime.fromisoformat(report["cutoff_trt"]).astimezone(timezone.utc)

    @lru_cache(maxsize=None)
    def officials(url, stamp, digest):
        filename = f"raw/{digest}.html"
        if manifest.get(filename) != digest:
            raise ValueError("DFB document is absent from the sealed package")
        return list(dfb_results((dfb / filename).read_bytes(),
                                {"url": url, "captured_at": stamp, "sha256": digest},
                                cutoff, team_crosswalk=PILOT_TEAMS))

    results = {}
    used_official_ids = set()
    for event, row in report["events"].items():
        if row["pilot"] != "ACCEPTED":
            continue
        expected = row["dfb"]
        source = expected["source"]
        official_id = expected["official_event_id"]
        matches = [result for result in officials(source["url"], source["captured_at"], source["sha256"])
                   if result["official_event_id"] == official_id]
        if len(matches) != 1 or official_id in used_official_ids:
            raise ValueError(f"Ambiguous DFB result for {event}")
        official = matches[0]
        raw = gzip.decompress((espn / "espn" / f"{event}.json.gz").read_bytes())
        if decide(official, event, raw, row["espn"], cutoff) != "PILOT_ACCEPTED":
            raise ValueError(f"Raw DFB/ESPN pair conflicts for {event}")
        used_official_ids.add(official_id)
        results[event] = (max(utc(source["captured_at"]), utc(row["espn"]["observed_at"])),
                          {"league": "de.2", "kickoff": official["kickoff_at"],
                           "teams": official["teams"], "score": official["score"],
                           "policy": POLICY, "dfb": source, "espn": row["espn"]})
    return results
