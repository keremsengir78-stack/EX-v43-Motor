"""Replay original fixture and weather documents without new source requests."""
from datetime import datetime, UTC
from hashlib import sha256
import json
from pathlib import Path
import sys

from ex_history_archive import HistoryArchive, utc
from ex_pregame_weather import forecast
from ex_research_components import weather_vector

base, original, run_cache, open_package, weather_cache, review = map(Path, sys.argv[1:])
official_names = {
    "401885024": ("10668", "MDCC-Arena", "Avnet Arena"),
    "401885025": ("2317", "SchücoArena", "SchücoArena"),
    "401885029": ("10658", "Olympic Stadium Berlin", "Olympiastadion Berlin"),
    "401885026": ("3915", "Holstein-Stadion", "Holstein-Stadion"),
    "401885023": ("3839", "Eintracht-Stadion", "Eintracht-Stadion"),
}
alias = (base/"avnet-arena.html").read_bytes()
assert b"MDCC-Arena" in alias and b"Avnet Arena" in alias and b"2024" in alias
candidates = json.loads((open_package/"external-candidates.json").read_bytes())
result = {}
for day in ("2026-12-11", "2026-12-12"):
    capture = json.loads((original/"engine"/day/"capture.json").read_bytes())
    for row in capture["reports"]["de.2"]["records"]:
        event = row["event_id"]
        if event not in official_names:
            continue
        cache = HistoryArchive(run_cache, 0)
        raw, _ = cache._load(row["source"], row["source"]["url"])
        fixture = json.loads(raw)
        match, = fixture["header"]["competitions"]
        venue = fixture["gameInfo"]["venue"]
        assert match["id"]==event and utc(match["date"])==utc(row["kickoff_at"])
        assert {item["homeAway"]:item["team"]["id"] for item in match["competitors"]}==row["teams"]
        venue_id, espn_name, osm_name = official_names[event]
        assert (str(venue["id"]),venue["fullName"])==(venue_id,espn_name)
        candidate = candidates[event]
        geo_raw = (open_package/f"venue-{event}.json").read_bytes()
        assert sha256(geo_raw).hexdigest()==candidate["sha256"]
        point, = [item for item in json.loads(geo_raw) if item["osm_id"]==candidate["stadium"]["osm_id"]
                  and item["category"]=="leisure" and item["type"]=="stadium" and item["name"]==osm_name]
        coordinates = (float(point["lat"]),float(point["lon"]))
        forecast_meta = candidate["forecast"]["source"]

        class OfflineWeather:
            def get(self, url, parser, **kwargs):
                store = HistoryArchive(weather_cache, 0)
                raw, captured = store._load(forecast_meta, url)
                return parser(raw,captured), forecast_meta

        now = datetime.now(UTC)
        restored = forecast(OfflineWeather(), coordinates, row["kickoff_at"], lambda:now.isoformat())
        assert restored==candidate["forecast"]
        assert weather_vector(restored,row["kickoff_at"],now) is not None
        result[event] = {
            "kickoff_utc":row["kickoff_at"],"team_ids":row["teams"],"fixture_source":row["source"],
            "venue_id":venue_id,"fixture_venue_name":espn_name,"osm_venue_name":osm_name,
            "stadium_source":candidate["venue_lookup"],"stadium_sha256":candidate["sha256"],
            "stadium_match":"VERIFIED_IN_SOURCE_REPLAY",
            "alias_source": ("https://1.fc-magdeburg.de/ticketing/stadion-avnet-arena/ueber-das-stadion" if event=="401885024" else None),
            "alias_sha256":sha256(alias).hexdigest() if event=="401885024" else None,
            "forecast":restored,"measurement_status":"VALIDATED_HOURLY_FORECAST",
            "market_effect_status":"AWAITING_AUTHORIZED_MARKET_REVIEW"
        }
assert len(result)==5
(review/"weather-verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
