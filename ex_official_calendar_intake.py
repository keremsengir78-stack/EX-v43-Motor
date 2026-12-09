"""Offline admission of source-owned fixture calendars."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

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
        self.pending = {}
        for package in dict.fromkeys(map(Path, packages)):
            try:
                if (package / "crosscheck.json").is_file():
                    self._load_knvb(package)
                else:
                    self._load(package)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
                self.errors.append({"package": str(package), "error": str(error)})

    def _load_knvb(self, package):
        manifest = json.loads((package / "crosscheck.json").read_bytes())
        url = "https://www.knvb.nl/competities/keuken-kampioen-divisie/programma"
        raw = (package / "knvb.html").read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        captured = utc(manifest["captured_at"])
        if manifest["url"] != url or manifest["sha256"] != digest:
            raise ValueError("KNVB archive identity mismatch")
        html = raw.decode()
        months = "januari februari maart april mei juni juli augustus september oktober november december".split()
        local = ZoneInfo("Europe/Amsterdam")
        found = {}
        for item in manifest["rows"]:
            kickoff = utc(item["kickoff_utc"])
            if not captured < kickoff:
                raise ValueError("KNVB observation must predate kickoff")
            wall = kickoff.astimezone(local)
            date = f"{wall.day} {months[wall.month - 1]} {wall.year}"
            tables = re.findall(r'<div class="table-wrapper table-timetable".*?(?=<div class="table-wrapper|$)', html, re.S)
            rows = []
            for table in tables:
                if f" {date}</span>" not in table:
                    continue
                for row in table.split('<div class="row">')[1:]:
                    codes = re.findall(r'clubcode=([A-Z0-9]+)"', row)
                    direction = re.findall(r'class="value (home|away)"', row)
                    times = re.findall(r'class="value center">([0-9:]+)<', row)
                    if (direction == ["home", "away"] and codes == [item["knvb_club_codes"][s] for s in ("home", "away")]
                            and times == [wall.strftime("%H:%M")]):
                        rows.append(row)
            if len(rows) != 1 or item["espn_event_id"] in found:
                raise ValueError("KNVB candidate cannot be uniquely traced to HTML")
            # The source rows carry club codes. An ESPN locator cannot supply a missing KNVB event ID.
            found[item["espn_event_id"]] = {
                "scope": "FIXTURE_CANDIDATE_ONLY", "reason": "MISSING_OFFICIAL_EVENT_ID",
                "team_ids": item["team_ids"], "official_team_codes": item["knvb_club_codes"],
                "kickoff_at": kickoff.isoformat(), "url": url, "sha256": digest,
                "observed_at": captured.isoformat(),
            }
        self.pending.update(found)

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
        return {"sources": self.sources, "errors": self.errors, "pending_candidates": self.pending,
                "leagues": {league: ("PACKAGE_LOADED" if any(s["league"] == league for s in self.sources.values())
                                     else "NO_ARCHIVED_PACKAGE_OR_EXISTING_REVIEW_REQUIRED")
                            for league in ESPN_LEAGUES}}


def refresh_de2_calendar(packages, fixtures, archive, output, as_of):
    """Refresh known DFB calendars only for fixtures inside their live window."""
    from datetime import timedelta
    from ex_history_archive import BudgetExhausted, atomic_write

    starts = {utc(fixture["kickoff_at"]) for fixture in fixtures}
    days = {kickoff.date() for kickoff in starts if kickoff - timedelta(hours=48) <= as_of < kickoff}
    if not days:
        return [], []
    packages = CalendarIntake(packages)
    paths, errors = [], []
    for original in packages.sources.values():
        if original["league"] != "de.2":
            continue
        url = original["url"]
        try:
            live_start = max(kickoff - timedelta(hours=48) for kickoff in starts
                             if kickoff.date() in days and kickoff - timedelta(hours=48) <= as_of < kickoff)
            (raw, _), meta = archive.get(url, lambda raw, stamp: (raw, stamp),
                                         max_age=timedelta(minutes=30),
                                         reusable=lambda capture: capture[1] >= live_start)
            source = {"url": url, "final_url": url, "sha256": meta["sha256"],
                      "captured_at": meta["retrieved_at"]}
            rows = [row for day in sorted(days) for row in calendar_fixtures("de.2", raw.decode(), source, day)]
            if not rows:
                continue
            target = output / ("dfb-live-" + archive.digest(url.encode())[:12])
            atomic_write(target / "dfb.html", raw)
            atomic_write(target / "fixtures.json",
                         json.dumps({"source": source, "fixtures": rows}, ensure_ascii=False).encode())
            paths.append(target)
        except (OSError, ValueError, BudgetExhausted) as exc:
            errors.append({"source": url, "error": str(exc)})
    return paths, errors
