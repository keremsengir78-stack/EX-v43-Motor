"""Export descriptive match directions separately from selection approval."""
import csv


def write_directions(path, table, references, issues):
    matches = {}
    for event, kickoff, league, home, away, market, model, value, *_ in table:
        match = matches.setdefault((event, kickoff, league, home, away), {})
        match[market] = (model, value)

    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("event", "TRT", "league", "home", "away", "group", "direction",
                         "probability", "margin_pp", "basis", "reference_sample", "missing_form"))
        for identity, markets in matches.items():
            event = identity[0]
            values = {market: value for market, (_, value) in markets.items()}
            basis = markets["MS1"][0]
            sample = None
            issue = ""
            if any(value is None for value in values.values()):
                values, sample = references.get(event, (None, None))
                basis = "LIG_REFERANSI_MACA_OZEL_DEGIL" if values else "VERI_YETERSIZ"
                issue = issues.get(event) or "FORM_GIRDISI_EKSIK"
            groups = (("2.5 GOL", None), ("KG", None), ("1X2", None))
            if values:
                over, btts = values["2.5_UST"], values["KG_VAR"]
                home_win, away_win = values["MS1"], values["MS2"]
                groups = (
                    ("2.5 GOL", {"ÜST": over, "ALT": 1 - over}),
                    ("KG", {"VAR": btts, "YOK": 1 - btts}),
                    ("1X2", {"MS1": home_win, "X": 1 - home_win - away_win, "MS2": away_win}),
                )
            for group, outcomes in groups:
                direction, probability, margin = "", None, None
                if outcomes:
                    probability, runner_up, *_ = sorted(outcomes.values(), reverse=True)
                    direction = " / ".join(label for label, value in outcomes.items()
                                           if abs(probability - value) <= 1e-12)
                    margin = (probability - runner_up) * 100
                writer.writerow((*identity, group, direction, probability, margin, basis, sample, issue))
