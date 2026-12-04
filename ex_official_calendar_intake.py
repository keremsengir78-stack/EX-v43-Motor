"""Offline admission of source-owned fixture calendars."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from ex_espn_provider import ESPN_LEAGUES
from ex_history_archive import utc
from ex_history_sources import ESPN
from ex_official_calendar import calendar_fixtures

# Reviewed crosswalk of stable DFB slugs and ESPN club IDs. Names are display only.
DFB_TEAMS = dict(zip(
    ("arminia-bielefeld", "dynamo-dresden", "energie-cottbus", "vfl-osnabrueck",
     "1-fc-kaiserslautern", "spvgg-greuther-fuerth", "1-fc-nuernberg", "vfl-bochum",
     "karlsruher-sc", "holstein-kiel", "hannover-96", "hertha-bsc", "vfl-wolfsburg",
     "1-fc-magdeburg", "fc-st-pauli", "1-fc-heidenheim", "sv-darmstadt-98",
     "eintracht-braunschweig"),
    ("2506", "7017", "123", "7013", "130", "3070", "269", "121", "4471", "7884",
     "2428", "129", "138", "10382", "270", "6418", "3812", "3067"), strict=True))
ADAPTERS = {"de.2": ("dfb.html", "datencenter.dfb.de",
                     r"/datencenter/2-bundesliga/\d{4}-\d{4}/\d{1,2}", DFB_TEAMS)}


class CalendarIntake:
    def __init__(self, packages=()):
        self.errors = []
        self.sources = {}
        self.conflicts = set()
        self.matches = {}
        for package in dict.fromkeys(map(Path, packages)):
            try:
                self._load(package)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
                self.errors.append({"package": str(package), "error": str(error)})

    def _load(self, package):
        manifest = json.loads((package / "fixtures.json").read_bytes())
        source = manifest["source"]
        rows = manifest["fixtures"]
        league, = {r["league"] for r in rows}
        filename, host, path, crosswalk = ADAPTERS[league]
        url = urlsplit(source["url"])
        if (source["final_url"] != source["url"] or url.scheme != "https"
                or url.netloc != host or not re.fullmatch(path, url.path) or url.query or url.fragment):
            raise ValueError("Unapproved calendar URL")
        digest = source["sha256"]
        raw = (package / filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Calendar evidence hash mismatch")
        if digest in self.sources:
            return
        days = {utc(r["kickoff_at"]).date() for r in rows}
        html = raw.decode()
        parsed = [r for day in sorted(days) for r in calendar_fixtures(league, html, source, day)]
        def by_id(items):
            return {r["source_match_id"]: r for r in items}
        if (not parsed or len(by_id(parsed)) != len(parsed) or len(by_id(rows)) != len(rows)
                or by_id(parsed) != by_id(rows)):
            raise ValueError("Archived fixture rows differ from raw calendar")
        self.sources[digest] = dict(source, league=league, parsed_rows=len(parsed))
        for row in parsed:
            sides = tuple(crosswalk.get(row["source_team_ids"][side]) for side in ("home", "away"))
            if None in sides or len(set(sides)) != 2:
                continue
            key = league, utc(row["kickoff_at"]), sides
            old = self.matches.setdefault(key, row)
            if old["source_match_id"] != row["source_match_id"]:
                self.conflicts.add(key)

    def unique_provider_event(self, fixture, events):
        """Require one scheduled provider event for the directed IDs and UTC time."""
        from ex_history_sources import teams

        matches = []
        for event in events:
            containers = event.get("competitions") or []
            if len(containers) != 1:
                continue
            match = containers[0]
            try:
                if (event["id"] == match["id"] and
                        utc(event["date"]) == utc(match["date"]) == utc(fixture["kickoff_at"])
                        and teams(match) == fixture["team_ids"]):
                    matches.append(event)
            except (KeyError, ValueError, TypeError, AttributeError):
                continue
        return (len(matches) == 1 and matches[0]["id"] == fixture["event_id"]
                and matches[0].get("status", {}).get("type", {}).get("name") == "STATUS_SCHEDULED")

    def match(self, fixture, board, as_of):
        kickoff = utc(fixture["kickoff_at"])
        league = fixture["league"]
        sides = tuple(fixture.get("team_ids", {}).get(side) for side in ("home", "away"))
        key = league, kickoff, sides
        row = self.matches.get(key)
        if not row or key in self.conflicts:
            return None
        expected = f"{ESPN}/{ESPN_LEAGUES[league]}/scoreboard?dates={kickoff:%Y%m%d}"
        stamp = utc(row["source"]["captured_at"])
        if (board["url"] != expected or not re.fullmatch(r"[0-9a-f]{64}", board["sha256"])
                or not max(stamp, utc(board["retrieved_at"])) < as_of < kickoff):
            return None
        return {"kind": "REVIEWED_OFFICIAL_FIXTURE_CALENDAR", "url": row["source"]["url"],
                "sha256": row["source"]["sha256"], "reviewed_at": stamp.isoformat(),
                "official_match_url": row["official_match_url"], "official_event_id": row["source_match_id"],
                "official_team_ids": row["source_team_ids"], "espn_event_id": fixture["event_id"],
                "espn_team_ids": fixture["team_ids"], "kickoff_at": kickoff.isoformat()}

    def report(self):
        return {"sources": self.sources, "errors": self.errors,
                "leagues": {league: ("PACKAGE_LOADED" if any(s["league"] == league for s in self.sources.values())
                                     else "NO_ARCHIVED_PACKAGE_OR_EXISTING_REVIEW_REQUIRED")
                            for league in ESPN_LEAGUES}}
