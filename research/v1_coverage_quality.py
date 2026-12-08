"""Isolated V1 coverage and score-distribution challengers."""
from ex_performance_v1 import forecast, score_model
from research.performance_v1_approval import SETTINGS


def transfer(home, away, shift):
    """Redistribute expected goals without changing their sum or positivity."""
    change = max(.05 - home, min(away - .05, shift))
    return home + change, away - change


def alternatives(features, goal_environment):
    home, away, margin = features
    _, baseline = forecast(features, SETTINGS)
    h, a = baseline["lambda_home"], baseline["lambda_away"]
    # Existing league margin is unavailable below the model's minimum support.
    league = transfer(h, a, .15 * (margin or 0.))
    opponent_change = .10 * ((home[1][0] - home[0][0]) - (away[1][0] - away[0][0]))
    team = transfer(*league, opponent_change)
    total = h + a
    regularized = .8 * total + .2 * goal_environment
    return {
        "coverage_only": baseline,
        "league_strength_only": score_model(*league, 0.),
        "league_and_opponent_strength": score_model(*team, 0.),
        "goal_environment": score_model(h * regularized / total, a * regularized / total, 0.),
        "low_score_dependence": score_model(h, a, -.08),
    }
