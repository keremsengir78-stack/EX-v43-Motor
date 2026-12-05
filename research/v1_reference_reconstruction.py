"""Research-only eligibility for rebuilding the frozen V1 league reference."""

from ex_history_archive import utc

RULE_VERSION = "V1-FROZEN-LEAGUE-REFERENCE-REPLAY-1"


def reference_replay_status(forecast_cutoff, *, freeze_at, training_count, inputs_proven=False):
    """Require proof of the original method, availability and exact input cohort."""
    if utc(forecast_cutoff) <= utc(freeze_at):
        return "METHOD_NOT_FROZEN_AT_FORECAST_CUTOFF"
    if training_count < 30:
        return "FROZEN_LEAGUE_COHORT_BELOW_MINIMUM"
    if inputs_proven is not True:
        return "EXACT_INPUT_COHORT_OR_TIMING_UNPROVEN"
    return "ELIGIBLE_FOR_RESEARCH_RECONSTRUCTION"
