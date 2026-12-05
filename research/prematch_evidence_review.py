"""Review timestamped pregame evidence against a sealed research batch."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from ex_daily_research import daily_analysis
from ex_daily_selection import research_publication
from ex_performance_v1 import CANDIDATE
from ex_official_calendar_intake import CalendarIntake
from ex_history_archive import utc
from ex_performance_v1 import KEYS
from run_ex_prematch_archive import summary
from run_ex_prospective_pipeline import market_quote_chain
from run_ucl_matchday_inputs import observed_load

TRT = ZoneInfo("Europe/Istanbul")


def next_trt_days(cutoff):
    day = cutoff.astimezone(TRT).date()
    return tuple((day + timedelta(days=n)).isoformat() for n in (1, 2))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sealed_file(root, name):
    raw = (root / name).read_bytes()
    seal = json.loads((root / "seal.json").read_bytes())
    if digest(raw) != seal["sha256"][name]:
        raise ValueError(f"Invalid seal for {name}")
    return json.loads(raw)


def review(row, evidence, payload, board, board_event, cutoff, prior, observations=(), form=None, calendar_intake=None, board_events=()):
    event = row["event_id"]
    kickoff = utc(row["kickoff"])
    if not cutoff < kickoff:
        return {**(prior or {"markets": {}}), "fixture_status": "ARCHIVE_ONLY_STARTED", "changed": False}
    source_valid = False
    source_issue = evidence.get("error")
    try:
        if payload is None or utc(evidence["retrieved_at"]) >= cutoff:
            raise ValueError("prematch summary unavailable at cutoff")
        summary(json.dumps(payload), utc(evidence["retrieved_at"]), event, kickoff, row["teams"])
        if payload["header"]["competitions"][0]["status"]["type"]["name"] != "STATUS_SCHEDULED":
            raise ValueError("fixture no longer scheduled")
        source_valid = True
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        source_issue = source_issue or str(exc)

    fingerprint = ["decision-path-v3", evidence.get("sha256", source_issue), board.get("sha256"),
                   row["displayed_markets"], kickoff-timedelta(hours=48)<=cutoff,
                   list(observations), form, sorted(key for key, source in calendar_intake.sources.items()
                   if source["league"] == row["league"]) if calendar_intake else []]
    if (source_valid and prior and prior.get("fingerprint") == fingerprint
            and prior.get("summary_source", {}).get("retrieved_at") == evidence.get("retrieved_at")):
        return {**prior, "changed": False}
    checked = utc(evidence["retrieved_at"]) if source_valid else utc(board["retrieved_at"])
    display = row["displayed_markets"]
    identity = dict(event_id=event, league=row["league"], date=kickoff.date().isoformat(),
                    kickoff_at=row["kickoff"], team_ids=row["teams"], **row["names"],
                    fixture_source=board["url"], fixture_checked_at=board["retrieved_at"])
    quote_attempts, quotes, load = [], [], {}
    if source_valid:
        odds = board_event["competitions"][0].get("odds") if board_event else None
        quotes, quote_attempts = market_quote_chain(odds, board, payload, evidence, row["kickoff"], as_of=cutoff)
        try:
            load = observed_load({"lastFiveGames": payload.get("lastFiveGames") or []},
                                 row["teams"].values(), checked, kickoff)
        except (ValueError, KeyError, TypeError, AttributeError):
            load = {}
    decisions = daily_analysis(identity, display, None, cutoff, board_evidence=board,
                               observations={"summary_source": evidence} if source_valid else {},
                               quotes=quotes, archived_research_only=True, calendar_intake=calendar_intake if (source_valid and calendar_intake
                                   and calendar_intake.unique_provider_event(identity, board_events)) else None)
    context = {}
    for side, team_id in row["teams"].items():
        published_rosters = [item for item in (payload or {}).get("rosters", ())
                             if source_valid and item.get("team", {}).get("id") == team_id
                             and item.get("roster")]
        context[side] = dict(team_id=team_id, workload=load.get(team_id),
                             recovery="KICKOFF_TO_KICKOFF_PROXY" if load.get(team_id, {}).get("matches_shown") else "UNKNOWN",
                             confirmed_injuries=None, confirmed_suspensions=None, doubtful_players=None,
                             lineup_status="PROVIDER_ROSTER_PRESENT_REVIEW_REQUIRED" if published_rosters else "UNKNOWN",
                             player_effect_scenario="UNAVAILABLE_NO_APPROVED_PLAYER_EFFECT")
    articles = {str(article["id"]): article
                for article in ((payload or {}).get("news") or {}).get("articles", [])
                if "id" in article}
    if source_valid:
        for observation in observations:
            article = articles.get(observation["article_id"])
            side = observation["side"]
            if not article or observation["team_id"] != row["teams"].get(side):
                continue
            published = utc(article["published"])
            if not published <= checked < cutoff:
                continue
            context[side].setdefault("reported_player_statuses", []).append({
                **observation, "published_at": published.isoformat(), "observed_at": checked.isoformat(),
                "url": article["links"]["web"]["href"], "summary_sha256": evidence["sha256"],
                "production_context_accepted": False,
            })
    markets = {}
    for market in KEYS:
        value = decisions["market_values"][market]
        status = decisions["auto_control_by_market"][market]
        observations = [q for attempt in quote_attempts for q in attempt["research_only_quotes"]
                        if q["market"] == market]
        if not source_valid:
            status = {**status, "status": "BLOCKED", "ex_final_allowed": False,
                      "issues": [*status["issues"], "fixture:summary_unverified"]}
        minimums = {"venue5": 5} if row["displayed_model"] == "Saha-5" else {
            "venue5": 5, "venue10": 10, "current_season": 1, "previous_season_venue": 1}
        valid_form = bool(source_valid and form and all(
            form.get(side, {}).get("team_id") == team_id
            and all(form[side]["counts"].get(key, 0) >= minimum for key, minimum in minimums.items())
            for side, team_id in row["teams"].items()))
        publication = research_publication(identity, cutoff.isoformat(),
            CANDIDATE if row["displayed_model"] == "PERFORMANCE-V1" else row["displayed_model"],
            (display or {}).get(market), form_verified=valid_form)
        markets[market] = dict(research_publication=publication,
                               production_score=decisions["production_scores"][market], model=row["displayed_model"], probability=(display or {}).get(market),
                               odds=value.get("observed_quotes", []), research_odds=observations,
                               quote_attempts=[(item["payload"], item["unresolved"].get(market)) for item in quote_attempts
                                               if market in item["requested_markets"]],
                               decision=status)
    return dict(fixture_status="ESPN_IDENTITY_RECHECKED" if source_valid else "SUMMARY_UNVERIFIED",
                official_fixture=decisions["fixture_evidence"], live_window=decisions["live_evidence_window"],
                summary_source=evidence, summary_issue=source_issue, fingerprint=fingerprint,
                context=context, markets=markets, changed=True)


def form_package_links(package, fixtures, cutoff):
    """Locate exact event uses. This diagnostic never admits independent form."""
    report = json.loads((package / "report.json").read_bytes())
    result = {"inventory_events": len(report["matches"]), "linked_events": [], "accepted_events": 0,
              "new_complete_windows": 0}
    matches = {r["espn_event_id"]: r for r in report["matches"]}
    links = {}
    for event, row in fixtures.items():
        if row["row"]["league"] != "de.2":
            continue
        for side, form in (row.get("form_evidence") or {}).items():
            for window, evidence in form["windows"].items():
                for item in evidence:
                    if item["event_id"] in matches:
                        links.setdefault(item["event_id"], []).append([event, side, window])
    if links:
        files = {"dfb13.html", *(matches[key]["espn_source"] for key in links)}
        for filename in files:
            source = report["sources"][filename]
            if digest((package / filename).read_bytes()) != source["sha256"] or utc(source["captured_at"]) >= cutoff:
                raise ValueError("Form package document hash or cutoff mismatch")
        result["linked_events"] = [{"event_id": event, "uses": uses,
                                    "status": "REQUIRES_STANDARD_INDEPENDENT_SOURCE_ACCEPTANCE"}
                                   for event, uses in sorted(links.items())]
    return result


def write_final_selections(path, fixtures):
    selections = []
    for event, fixture in fixtures.items():
        if fixture["fixture_status"] != "ESPN_IDENTITY_RECHECKED":
            continue
        row = fixture["row"]
        for market, item in fixture["markets"].items():
            decision = item["decision"]
            if decision["status"] == "FINAL" and decision["ex_final_allowed"] is True:
                selections.append((row["kickoff_trt"], event, row["names"]["home"], row["names"]["away"],
                                   market, decision["ex_g"]["probability"]))
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["kickoff_trt", "event", "home", "away", "market", "ex_g"])
        writer.writerows(sorted(selections))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("boards", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("cutoff")
    parser.add_argument("days", nargs="*")
    parser.add_argument("--previous", type=Path, action="append", default=[])
    parser.add_argument("--historical-form-package", type=Path)
    parser.add_argument("--player-reviews", type=Path)
    parser.add_argument("--form-audit", type=Path)
    parser.add_argument("--official-calendar-package", type=Path, action="append", default=[])
    parser.add_argument("--league")
    parser.add_argument("--v1-original-batch", type=Path)
    parser.add_argument("--v1-addition", type=Path, action="append", default=[])
    parser.add_argument("--v1-settlements", type=Path)
    args = parser.parse_args(argv)
    if bool(args.v1_original_batch) != bool(args.v1_settlements):
        parser.error("V1 approval requires an original batch and a verified settlement archive")
    cutoff = datetime.now(timezone.utc) if args.cutoff == "now" else utc(args.cutoff)
    days = args.days or next_trt_days(cutoff)
    base = sealed_file(args.base, "report.json")
    sources = json.loads((args.output / "sources.json").read_bytes())
    board_index = {r["sha256"]: {**r, "retrieved_at": r["observed_at"]}
                   for r in sealed_file(args.boards, "raw/sources.json") if "sha256" in r}
    previous = {}
    for archive in args.previous:
        previous.update(sealed_file(archive, "report.json")["fixtures"])
    player_reviews = json.loads(args.player_reviews.read_bytes()) if args.player_reviews else {}
    form_audit = json.loads(args.form_audit.read_bytes()) if args.form_audit else {}
    calendar_intake = CalendarIntake(args.official_calendar_package)
    fixtures = {}
    csv_rows = []
    verified_boards = {}
    for row in base["fixtures"]:
        if utc(row["kickoff"]).astimezone(TRT).date().isoformat() not in days or (args.league and row["league"] != args.league):
            continue
        event = row["event_id"]
        if event in fixtures:
            if fixtures[event]["row"] != row:
                raise ValueError(f"Conflicting sealed records for event {event}")
            continue
        board = board_index[row["source_sha256"]]
        board_digest = board["sha256"]
        if board_digest not in verified_boards:
            board_raw = (args.boards / "raw" / f"{board_digest}.json").read_bytes()
            if digest(board_raw) != board_digest:
                raise ValueError("Archive scoreboard hash mismatch")
            verified_boards[board_digest] = json.loads(board_raw)["events"]
        board_events = verified_boards[board_digest]
        board_event = next(x for x in board_events if x["id"] == event)
        source = sources.get(event, {"error": "source not collected"})
        payload = None
        if "sha256" in source:
            raw = (args.output / "raw" / f"{source['sha256']}.json").read_bytes()
            assert digest(raw) == source["sha256"]
            payload = json.loads(raw)
        evaluated = review(row, source, payload, board, board_event, cutoff, previous.get(event), player_reviews.get(event, ()), form_audit.get(event), calendar_intake, board_events)
        candidate = calendar_intake.pending.get(event)
        if (candidate and candidate["team_ids"] == row["teams"]
                and utc(candidate["kickoff_at"]) == utc(row["kickoff"])
                and utc(candidate["observed_at"]) < cutoff):
            evaluated["calendar_candidate"] = candidate
        evaluated.update(row=row, form_evidence=form_audit.get(event))
        fixtures[event] = evaluated
        for market in KEYS:
            item = evaluated["markets"].get(market, {})
            odds = item.get("odds", [])
            research_odds = item.get("research_odds", [])
            cell = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            csv_rows.append([event, row["kickoff_trt"], row["league"], row["names"]["home"], row["names"]["away"],
                             market, row["displayed_model"], (row["displayed_markets"] or {}).get(market),
                             evaluated["fixture_status"], evaluated.get("official_fixture", {}).get("status"),
                             bool(evaluated.get("live_window")), cell(odds), cell(research_odds),
                             item.get("research_publication", {}).get("status", "ARCHIVE_ONLY"),
                             item.get("production_score", {}).get("status", "ARCHIVE_ONLY"),
                             item.get("decision", {}).get("status", "ARCHIVE_ONLY"),
                             cell(item.get("decision", {}).get("issues", []) or (["PROBABILITY_INPUT_MISSING"] if (row["displayed_markets"] or {}).get(market) is None else [])),
                             cell(evaluated.get("context", {})),
                             cell(form_audit.get(event) or (row.get("coverage_update") or {}).get("detail", [])),
                             (row.get("coverage_update") or {}).get("model") and base["sealed_at"] or base.get("base_commit")])
    out = args.output
    form_package_status = None
    if args.historical_form_package:
        try:
            form_package_status = form_package_links(args.historical_form_package, fixtures, cutoff)
        except (OSError, ValueError, KeyError, TypeError) as error:
            form_package_status = {"status": "BLOCKED", "error": str(error), "new_complete_windows": 0}
    (out / "report.json").write_text(json.dumps(dict(cutoff=cutoff.isoformat(),
        cutoff_trt=cutoff.astimezone(TRT).isoformat(), fixtures=fixtures,
        forecast_changes=0, source_count=len(sources), calendar_intake=calendar_intake.report(),
        target_days=list(days), historical_form_package=form_package_status), ensure_ascii=False, indent=2)+'\n')
    candidates = sorted(
        ([event, market, item["model"], item["probability"], item["decision"]["status"]]
         for event, row in fixtures.items() for market, item in row["markets"].items()
         if row["fixture_status"] != "ARCHIVE_ONLY_STARTED"
         and item["research_publication"]["status"] == "PUBLISHABLE_RESEARCH" and item["probability"] >= .70),
        key=lambda candidate: (-candidate[3], candidate[0], candidate[1]))
    with (out / "candidates.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["event", "match", "kickoff_trt", "market", "model", "research_probability", "production_decision"])
        for event, market, model, probability, decision in candidates:
            row = fixtures[event]["row"]
            writer.writerow([event, row["names"]["home"] + "–" + row["names"]["away"],
                             row["kickoff_trt"], market, model, probability, decision])
    with (out / "markets.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["event", "kickoff_trt", "league", "home", "away", "market", "model", "research_probability",
                         "fixture_check", "official_fixture_gate", "live_window", "verified_odds", "research_odds",
                         "research_publication", "production_score", "production_decision", "production_issues", "team_context", "form_audit", "forecast_seal_or_commit"])
        writer.writerows(csv_rows)
    final_path = out / "final-selections.csv"
    write_final_selections(final_path, fixtures)
    approval_paths = []
    if args.v1_original_batch:
        from research.performance_v1_approval import run as run_v1_approval

        approval = run_v1_approval(args.v1_original_batch, args.v1_addition,
                                   args.v1_settlements, fixtures, cutoff)
        (out / "v1-approval.json").write_text(json.dumps(approval, indent=2) + "\n")
        with (out / "v1-approved-selections.csv").open("w", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["event", "TRT", "match", "market", "probability", "bookmaker",
                             "decimal_odds", "break_even", "calibration_id"])
            for s in approval["selections"]:
                writer.writerow([s["event_id"], s["kickoff_trt"], s["match"]["home"] + "–" + s["match"]["away"],
                                 s["market"], s["calibrated_probability"], s["bookmaker"],
                                 s["decimal_odds"], s["break_even"], s["calibration_id"]])
        approval_paths = [out / "v1-approval.json", out / "v1-approved-selections.csv"]
    paths = [out / n for n in ("report.json", "markets.csv", "sources.json", "candidates.csv")] + [final_path]
    (out / "seal.json").write_text(json.dumps({"sha256": {p.name:digest(p.read_bytes()) for p in paths + approval_paths}}, indent=2)+'\n')


if __name__ == "__main__":
    main()
