"""Fresh, fixture-scoped availability and rotation discovery for daily forecasts."""
from datetime import timedelta
import json
import re

from ex_espn_provider import ESPN_LEAGUES
from ex_history_archive import BudgetExhausted, source_error, utc
from ex_history_sources import ESPN


TOPICS = {
    "important_absences": re.compile(r"\b(injur\w*|ruled out|unavailab\w*|doubtful|fitness|absen\w*)\b", re.I),
    "suspensions": re.compile(r"\b(suspens\w*|suspended|banned|ban|red card)\b", re.I),
    "rotation": re.compile(r"\b(rotat\w*|line[ -]?up|squad|team news|rested|starting xi)\b", re.I),
}


def news_articles(raw, _):
    articles = json.loads(raw)["articles"]
    if not isinstance(articles, list) or any(not isinstance(item, dict) for item in articles):
        raise ValueError("Unrecognized provider news response")
    return articles


def matching_news(articles, club, opponent, event, kickoff, observed):
    findings = {topic: [] for topic in TOPICS}
    for article in articles:
        try:
            published = utc(article["published"])
            revised = utc(article.get("lastModified") or article["published"])
            if not kickoff - timedelta(hours=48) <= published <= revised <= observed < kickoff:
                continue
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        tags = article.get("categories") or []
        tags = [tag for tag in tags if isinstance(tag, dict)]
        teams = {str(tag.get("teamId", "")) for tag in tags if tag.get("type") == "team"}
        event_match = any(tag.get("type") == "event" and str(tag.get("eventId")) == event for tag in tags)
        # Team-tagged articles can be useful leads. A two-team tag does not identify
        # the event, and neither signal assigns a player status to a team.
        if club not in teams:
            continue
        title = article.get("headline") or ""
        body = article.get("description") or ""
        for topic, pattern in TOPICS.items():
            if pattern.search(f"{title} {body}"):
                findings[topic].append({
                    "article_id": article.get("id"), "headline": title, "description": body,
                    "published_at": published.isoformat(), "last_modified_at": revised.isoformat(),
                    "article_url": ((article.get("links") or {}).get("web") or {}).get("href"),
                    "binding": "EVENT_TAG" if event_match else "BOTH_TEAMS" if opponent in teams else "TEAM_ONLY",
                })
    return {topic: {"status": "REVIEW_REQUIRED" if items else "UNKNOWN", "leads": items}
            for topic, items in findings.items()}


def collect_live_team_context(archive, manifest):
    """Query both teams again on each live run and reuse only within that run."""
    sources, fixtures = {}, {}
    for league, report in manifest["reports"].items():
        for fixture in report["records"]:
            kickoff = utc(fixture["kickoff_at"])
            now = archive.clock()
            if not now < kickoff <= now + timedelta(hours=96):
                continue
            event = fixture["event_id"]
            result = {"event_id": event, "league": league, "kickoff_at": fixture["kickoff_at"],
                      "status": "DISCOVERY_ONLY", "teams": {}}
            for side, club in fixture["teams"].items():
                opponent = fixture["teams"]["away" if side == "home" else "home"]
                url = f"{ESPN}/{ESPN_LEAGUES[league]}/news?team={club}&limit=10"
                if url not in sources:
                    try:
                        sources[url] = archive.get(url, news_articles, max_age=timedelta(0),
                                                   content_schema="team-news-v1")
                    except (BudgetExhausted, OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                        sources[url] = source_error("prematch_team_news", url, exc)
                read = sources[url]
                item = {"team_id": club, "queried_url": url}
                if isinstance(read, dict):
                    item.update(query_status="UNAVAILABLE", error=read,
                                topics={topic: {"status": "UNKNOWN", "leads": []} for topic in TOPICS})
                else:
                    articles, meta = read
                    item.update(query_status="OBSERVED", source=meta,
                                topics=matching_news(articles, club, opponent, event, kickoff, utc(meta["retrieved_at"])))
                result["teams"][side] = item
            fixtures[event] = result
    return fixtures
