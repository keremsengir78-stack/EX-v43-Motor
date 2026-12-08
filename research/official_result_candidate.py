"""Versioned research-only admission of official regulation results."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from ex_history_archive import utc
from ex_official_calendar import dfb_second_division_fixtures
from ex_official_calendar_intake import DFB_TEAMS

RULE_VERSION = "OFFICIAL-REGULATION-RESULT-1"


def dfb_results(raw, source, cutoff, *, team_crosswalk=DFB_TEAMS):
    url = urlsplit(source["url"])
    observed = utc(source["captured_at"])
    if (url.scheme != "https" or url.netloc != "datencenter.dfb.de"
            or not re.fullmatch(r"/datencenter/2-bundesliga/\d{4}-\d{4}/\d{1,2}", url.path)
            or url.query or url.fragment or observed >= cutoff
            or hashlib.sha256(raw).hexdigest() != source["sha256"]):
        raise ValueError("DFB source identity, integrity or cutoff failure")
    chunks = re.split(r'(?=<div\s+class="c-MatchTable-row"\s*>)', raw.decode())
    for chunk in chunks:
        extracted = list(dfb_second_division_fixtures(chunk))
        if len(extracted) != 1:
            continue
        event, date, time, _, slugs, _, _ = extracted[0]
        score = re.findall(r'<div class="c-MatchTable-score">\s*<a\b[^>]*>\s*(\d{1,2})\s*:\s*(\d{1,2})\s*</a>', chunk)
        sides = dict(zip(("home","away"), (team_crosswalk.get(slug) for slug in slugs), strict=True))
        kickoff = datetime.strptime(f"{date} {time}", "%d.%m.%Y %H:%M").replace(
            tzinfo=ZoneInfo("Europe/Berlin")).astimezone(timezone.utc)
        if (len(score) != 1 or None in sides.values() or sides["home"] == sides["away"]
                or observed < kickoff + timedelta(minutes=90)
                or re.search(r'(?i)nach verlängerung|elfmeterschießen|abgebrochen|annulliert', chunk)):
            continue
        goals = tuple(map(int, score[0]))
        if max(goals)>30:
            continue
        yield {"official_event_id":event,"league":"de.2","teams":sides,
               "kickoff_at":kickoff.isoformat(),"score":goals,"source":source,
               "regulation_basis":"DFB league matchday final score"}


def identity(row):
    return row["league"], row["teams"]["home"], row["teams"]["away"], utc(row["kickoff_at"])


def admit(fixtures, official, provider):
    """Require unique directed identity and reject every available conflict."""
    by_identity = defaultdict(list)
    ids = defaultdict(set)
    target_counts = defaultdict(int)
    for row in fixtures:
        target_counts[identity(row)] += 1
    for row in official:
        key = identity(row)
        by_identity[key].append(row)
        ids[(row["league"],row["official_event_id"])].add(key)
    result=[]
    for fixture in fixtures:
        key=identity(fixture)
        event=fixture["event"]
        matches=by_identity[key]
        verdict={"event":event,"league":fixture["league"],"status":"NO_ADMISSIBLE_OFFICIAL_DOCUMENT"}
        if matches:
            row=matches[0]
            observed=provider.get(event,[])
            if (target_counts[key]!=1 or len(matches)!=1
                    or len(ids[(row["league"],row["official_event_id"])])!=1):
                verdict["status"]="AMBIGUOUS_IDENTITY"
            elif any(identity(other)!=key for other in observed):
                verdict["status"]="PROVIDER_IDENTITY_CONFLICT"
            elif any(other.get("score") is not None and tuple(other["score"])!=tuple(row["score"])
                     for other in observed):
                verdict["status"]="SCORE_CONFLICT"
            else:
                verdict.update(status="ACCEPTED_OFFICIAL_RESEARCH_ONLY", official=row,
                               second_provider_final_count=sum(o.get("score") is not None for o in observed))
        result.append(verdict)
    return result
