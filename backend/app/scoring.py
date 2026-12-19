"""
Risk scoring service for Pipeline Monitor.

Computes a risk score (0-100) for a pipeline from its recent runs.
The higher the score, the more likely the pipeline needs attention.

Rules:
    1. Failure rate of the recent runs      -> up to 60 points
    2. Last run failed                       -> +15 points
    3. Last run much slower than usual       -> +20 (x1.5) or +35 (x2)
    4. No runs at all                        -> fixed score of 50 (unknown)

Levels:
    0-29   -> "low"
    30-59  -> "medium"
    60-100 -> "high"
"""

# Only the most recent runs are used (old history matters less)
MAX_RUNS = 10

# Weights of each rule
FAILURE_RATE_WEIGHT = 60
LAST_RUN_FAILED_POINTS = 15
SLOW_RUN_POINTS = 20       # last run at least 1.5x slower than average
VERY_SLOW_RUN_POINTS = 35  # last run at least 2x slower than average
NO_RUNS_SCORE = 50


def failure_rate(runs):
    """Return the share of failed runs (between 0.0 and 1.0)."""
    if not runs:
        return 0.0
    failed = sum(1 for run in runs if run["status"] == "failed")
    return failed / len(runs)


def slowness_points(runs):
    """Compare the last run duration with the average of the previous runs."""
    if len(runs) < 2:
        return 0  # not enough history to compare

    previous = runs[:-1]
    average = sum(run["duration_seconds"] for run in previous) / len(previous)
    if average == 0:
        return 0

    ratio = runs[-1]["duration_seconds"] / average
    if ratio >= 2:
        return VERY_SLOW_RUN_POINTS
    if ratio >= 1.5:
        return SLOW_RUN_POINTS
    return 0


def risk_level(score):
    """Translate a numeric score into a level."""
    if score >= 60:
        return "high"
    if score >= 30:
        return "medium"
    return "low"


def compute_risk_score(runs):
    """
    Compute the risk score of a pipeline.

    Args:
        runs: list of dicts ordered from oldest to newest, each with
              "status" ("success" or "failed") and "duration_seconds" (int).

    Returns:
        dict with "score" (int 0-100), "level" and "runs_analyzed".
    """
    if not runs:
        return {"score": NO_RUNS_SCORE, "level": "unknown", "runs_analyzed": 0}

    recent = runs[-MAX_RUNS:]

    score = failure_rate(recent) * FAILURE_RATE_WEIGHT
    if recent[-1]["status"] == "failed":
        score += LAST_RUN_FAILED_POINTS
    score += slowness_points(recent)

    score = round(min(score, 100))  # keep the score between 0 and 100
    return {"score": score, "level": risk_level(score), "runs_analyzed": len(recent)}
