"""Read named pre-match bookmakers and exact markets from Oddspedia event cards."""

import datetime as dt
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
import json
import re
from email.parser import BytesParser
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ex_cross_verify import norm
from ex_history_archive import utc

ROOT = "https://oddspedia.com"
LEAGUE_PAGES = {"de.2": "/football/germany/2-bundesliga",
                "UCL": "/football/europe/champions-league",
                "UEL": "/football/europe/europa-league",
                "UECL": "/football/europe/europa-conference-league"}
EVENT_URL = re.compile(r"https://oddspedia\.com/football/[a-z0-9-]+-\d+")
ALIASES = {"1fcmagdeburg": "magdeburg", "1fcnurnberg": "nurnberg", "herthaberlin": "herthabsc",
           "tsveintrachtbraunschweig": "eintrachtbraunschweig", "stuttgart": "vfbstuttgart",
           "internazionale": "intermilan", "internazionalemilano": "intermilan",
           "lille": "losclille"}


def team(name):
    key = norm(name)
    return ALIASES.get(key, key)


class Node:
    def __init__(self, tag="", attrs=()):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []

    def text(self):
        return " ".join("".join(child.text() if isinstance(child, Node) else child
                                for child in self.children).split())

    def nodes(self, *, tag=None, cls=None):
        for child in self.children:
            if isinstance(child, Node):
                if (tag is None or child.tag == tag) and (cls is None or cls in child.attrs.get("class", "").split()):
                    yield child
                yield from child.nodes(tag=tag, cls=cls)


class Document(HTMLParser):
    void = set("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.stack = [self.root]
        self.feed(raw.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in self.void:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def sports_events(document):
    def walk(item):
        if isinstance(item, dict):
            if item.get("@type") == "SportsEvent":
                yield item
            for value in item.values():
                yield from walk(value)
        elif isinstance(item, list):
            for value in item:
                yield from walk(value)

    for node in document.nodes(tag="script"):
        if node.attrs.get("type") == "application/ld+json":
            yield from walk(json.loads(node.text()))


def event_urls(raw, day):
    links = {}
    for event in sports_events(Document(raw).root):
        url = event.get("url", "")
        if EVENT_URL.fullmatch(url) and utc(event["startDate"]).date() == day:
            links[url] = event
    return list(links.values())


def rows(raw, source, fixture):
    if not EVENT_URL.fullmatch(source["source"]):
        return
    page = Document(raw).root
    competition = ROOT + LEAGUE_PAGES[fixture["league"]]
    breadcrumbs = [json.loads(node.text()) for node in page.nodes(tag="script")
                   if node.attrs.get("type") == "application/ld+json"]
    if not any(item.get("item", {}).get("@id") == competition
               for block in breadcrumbs if block.get("@type") == "BreadcrumbList"
               for item in block.get("itemListElement", [])):
        return
    expected = team(fixture["home"]), team(fixture["away"])
    match = [event for event in sports_events(page)
             if event.get("url") == source["source"]
             and event.get("eventStatus") == "https://schema.org/EventScheduled"
             and event.get("sport") == "Football"
             and utc(event["startDate"]) == utc(fixture["kickoff_at"])
             and (team(event.get("homeTeam", {}).get("name", "")),
                  team(event.get("awayTeam", {}).get("name", ""))) == expected]
    if len(match) != 1 or not all(expected):
        return
    for card in page.nodes(cls="matchup-odds-comparison-card"):
        header = next(card.nodes(cls="matchup-odds-comparison-card__header"), Node()).text()
        if header == "Both Teams to Score":
            scopes = [(card, {"Yes": ("KG_VAR", "YES", None)})]
        elif header == "Total Goals":
            scopes = [(line, {"Over": ("2.5_UST", "OVER", 2.5)})
                      for line in card.nodes(cls="matchup-handicap-line")
                      if next(line.nodes(cls="matchup-handicap-line-info"), Node()).text() == "2.5"]
        else:
            continue
        for scope, selections in scopes:
            for box in scope.nodes(cls="odd-box-with-label"):
                label = next(box.nodes(cls="odd-box-with-label__label"), Node()).text()
                value = next(box.nodes(cls="odd-box-with-label__value"), Node()).text()
                logo = next(box.nodes(cls="odd-box-with-label__bookmaker-image"), Node())
                bookmaker = next(logo.nodes(tag="img"), Node()).attrs.get("alt")
                if label in selections and bookmaker and re.fullmatch(r"\d{1,4}\.\d{1,3}", value):
                    market, selection, line = selections[label]
                    yield {**fixture, "market": market, "selection": selection, "line": line,
                           "status": "OPEN", "period": "FULL_TIME", "bookmaker": bookmaker,
                           "decimal_odds": float(value), "observed_at": source["observed_at"]}


def download(url):
    with TemporaryDirectory() as tmp:
        headers, body = Path(tmp) / "headers", Path(tmp) / "page"
        result = subprocess.run(
            ["curl", "--silent", "--show-error", "--fail", "--max-time", "8",
             "--max-filesize", "5000000", "--proto", "=https", "--header", "Accept: text/html",
             "--dump-header", str(headers), "--output", str(body), url],
            capture_output=True, check=False,
        )
        if result.returncode:
            raise OSError(f"Oddspedia request failed (curl {result.returncode})")
        retrieved = dt.datetime.now(dt.timezone.utc)
        response = headers.read_bytes().strip().split(b"\r\n\r\n")[-1]
        status, _, raw_headers = response.partition(b"\r\n")
        if not re.fullmatch(rb"HTTP/\S+ 200(?: .*)?", status):
            raise ValueError("Oddspedia did not return an event page")
        fields = BytesParser().parsebytes(raw_headers)
        data = body.read_bytes()
        dated = parsedate_to_datetime(fields["Date"])
        age = int(fields.get("Age", "0"))
    if (len(data) > 5_000_000 or dated.tzinfo is None or not 0 <= age <= 1800
            or abs((dated - retrieved).total_seconds()) > 1800):
        raise ValueError("Oddspedia response is oversized or stale")
    # The price timestamp represents the observed page snapshot, not a bookmaker update timestamp.
    return data, retrieved, min(dated, retrieved) - dt.timedelta(seconds=age)
