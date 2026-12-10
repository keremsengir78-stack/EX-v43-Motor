"""Build the review table solely from the sealed local batch."""
from datetime import datetime
from pathlib import Path
import csv
import json

root = Path(__file__).resolve().parent
batches = root.parent
evidence = batches / "de2-round15-review-packet-20261210"
original = batches / "de2-round15-components-20261210"

def read(folder, name):
    return json.loads((folder / name).read_bytes())

def main():
    package = read(evidence, "review-packet.json")
    weather = read(evidence, "weather-verification.json")
    match_index = {m["event_id"]: m for m in read(original, "components.json")["matches"] if m["live_window"]}
    rows = []
    for row in package["records"]:
        event, market = row["fixture_id"], row["market"]
        match = match_index[event]
        observation = weather[event]["forecast"]
        observed_at = observation["source"]["retrieved_at"]
        lag = (datetime.fromisoformat(observed_at) - datetime.fromisoformat(row["cutoff_utc"])).total_seconds()
        assert lag > 0
        blockers = match["market_blockers"][market]
        assert "context:unverified" in blockers
        assert not any(match["weights_accepted_by_market"][market].values())
        value = row["candidate_team_strength_score"]
        met = observation["values"]
        rows.append({
            "event": event, "match": row["match"], "market": market, "cutoff_utc": row["cutoff_utc"],
            "strength_formula": "mean(home,away) of sum([.40,.30,.20,.10]*market_window_rates)",
            "strength_candidate": value, "strength_weighted_points_if_approved": round(50 * value, 6),
            "league_reference": row["same_cutoff_league_reference"],
            "strength_source": f"../de2-round15-review-packet-20261210/strength-inputs.json#/{event}",
            "external_formula": "sigmoid(beta0+betaT*T/30+betaP*P/100+betaW*W/50)",
            "external_coefficients": "No approved beta vector",
            "scaled_T": met["temperature_2m"]/30, "scaled_P": met["precipitation_probability"]/100,
            "scaled_W": met["wind_speed_10m"]/50,
            "external_contribution": "UNAVAILABLE",
            "external_source_url": observation["source"]["url"],
            "external_source_sha256": observation["source"]["sha256"],
            "weather_observed_utc": observed_at, "weather_lag_seconds": round(lag, 3),
            "context_current": "BLOCKED",
            "context_v01": "BLOCKED_BILATERAL_CONTEXT_AND_VALIDATED_UNKNOWN_ROTATION_MODEL",
            "rotation_v01": "BELİRSİZ",
            "rotation_is_sole_blocker": False, "rotation_alone_blocks_under_v01": False,
            "production_sealable_under_v01": False,
            "original_auto_control_issues": "|".join(blockers),
        })
    assert len(rows) == len({(r["event"],r["market"]) for r in rows}) == 20
    with (root / "20-pazar.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    counts = {
        "markets": len(rows), "blocked_by_rotation_alone_now": sum(r["rotation_is_sole_blocker"] for r in rows),
        "rotation_requirement_alone_removed": len(rows),
        "complete_context_pass_under_v01": sum(r["context_v01"] == "PASS" for r in rows),
        "sealable_under_v01": sum(r["production_sealable_under_v01"] for r in rows),
        "approved_component_reviews": 0, "source_requests": 0,
    }
    (root / "counts.json").write_text(json.dumps(counts, indent=2) + "\n")

if __name__ == "__main__":
    main()
