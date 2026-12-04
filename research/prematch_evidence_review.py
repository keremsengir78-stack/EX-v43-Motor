"""Review timestamped pregame evidence against a sealed research batch."""
import argparse
import csv
from datetime import timedelta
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
        return {"fixture_status": "ARCHIVE_ONLY_STARTED", "changed": False, "markets": {}}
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

    fingerprint = ["decision-path-v2", evidence.get("sha256", source_issue), board.get("sha256"),
                   row["displayed_markets"], kickoff-timedelta(hours=48)<=cutoff,
                   list(observations), form, sorted(calendar_intake.sources) if calendar_intake else []]
    if (prior and prior.get("fingerprint") == fingerprint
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
                               quotes=quotes, calendar_intake=calendar_intake if (source_valid and calendar_intake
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
            display[market], form_verified=valid_form)
        markets[market] = dict(research_publication=publication,
                               production_score=decisions["production_scores"][market], model=row["displayed_model"], probability=display[market],
                               odds=value.get("observed_quotes", []), research_odds=observations,
                               quote_attempts=[(item["payload"], item["unresolved"].get(market)) for item in quote_attempts
                                               if market in item["requested_markets"]],
                               decision=status)
    return dict(fixture_status="ESPN_IDENTITY_RECHECKED" if source_valid else "SUMMARY_UNVERIFIED",
                official_fixture=decisions["fixture_evidence"], live_window=decisions["live_evidence_window"],
                summary_source=evidence, summary_issue=source_issue, fingerprint=fingerprint,
                context=context, markets=markets, changed=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("boards", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("cutoff")
    parser.add_argument("days", nargs="+")
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--player-reviews", type=Path)
    parser.add_argument("--form-audit", type=Path)
    parser.add_argument("--official-calendar-package", type=Path, action="append", default=[])
    parser.add_argument("--league")
    args = parser.parse_args(argv)
    cutoff = utc(args.cutoff)
    base = sealed_file(args.base, "report.json")
    sources = json.loads((args.output / "sources.json").read_bytes())
    board_index = {r["sha256"]: {**r, "retrieved_at": r["observed_at"]}
                   for r in sealed_file(args.boards, "raw/sources.json") if "sha256" in r}
    previous = sealed_file(args.previous, "report.json")["fixtures"] if args.previous else {}
    player_reviews = json.loads(args.player_reviews.read_bytes()) if args.player_reviews else {}
    form_audit = json.loads(args.form_audit.read_bytes()) if args.form_audit else {}
    calendar_intake = CalendarIntake(args.official_calendar_package)
    fixtures = {}
    csv_rows = []
    verified_boards = {}
    for row in base["fixtures"]:
        if row["kickoff_trt"][:10] not in args.days or (args.league and row["league"] != args.league):
            continue
        event = row["event_id"]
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
        evaluated.update(row=row, form_evidence=form_audit.get(event))
        fixtures[event] = evaluated
        for market in KEYS:
            item = evaluated["markets"].get(market, {})
            odds = item.get("odds", [])
            research_odds = item.get("research_odds", [])
            cell = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            csv_rows.append([event, row["kickoff_trt"], row["league"], row["names"]["home"], row["names"]["away"],
                             market, row["displayed_model"], row["displayed_markets"][market],
                             evaluated["fixture_status"], evaluated.get("official_fixture", {}).get("status"),
                             bool(evaluated.get("live_window")), cell(odds), cell(research_odds),
                             item.get("research_publication", {}).get("status", "ARCHIVE_ONLY"),
                             item.get("production_score", {}).get("status", "ARCHIVE_ONLY"),
                             item.get("decision", {}).get("status", "ARCHIVE_ONLY"),
                             cell(item.get("decision", {}).get("issues", [])),
                             cell(evaluated.get("context", {})),
                             cell(form_audit.get(event) or (row.get("coverage_update") or {}).get("detail", [])),
                             (row.get("coverage_update") or {}).get("model") and base["sealed_at"] or base.get("base_commit")])
    out = args.output
    (out / "report.json").write_text(json.dumps(dict(cutoff=cutoff.isoformat(),
        cutoff_trt=cutoff.astimezone(TRT).isoformat(), fixtures=fixtures,
        forecast_changes=0, source_count=len(sources), calendar_intake=calendar_intake.report()), ensure_ascii=False, indent=2)+'\n')
    candidates = sorted(
        ([event, market, item["model"], item["probability"], item["decision"]["status"]]
         for event, row in fixtures.items() for market, item in row["markets"].items()
         if item["research_publication"]["status"] == "PUBLISHABLE_RESEARCH" and item["probability"] >= .70),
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
    paths = [out / n for n in ("report.json", "markets.csv", "sources.json", "candidates.csv")]
    (out / "seal.json").write_text(json.dumps({"sha256": {p.name:digest(p.read_bytes()) for p in paths}}, indent=2)+'\n')


if __name__ == "__main__":
    main()
