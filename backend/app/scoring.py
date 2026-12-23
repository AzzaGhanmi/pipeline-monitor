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


def slowness_ratio(runs):
    """How many times slower the last run is compared to the average of the previous ones."""
    if len(runs) < 2:
        return None  # not enough history to compare

    previous = runs[:-1]
    average = sum(run["duration_seconds"] for run in previous) / len(previous)
    if average == 0:
        return None
    return runs[-1]["duration_seconds"] / average


def slowness_points(runs):
    """Points given when the last run is abnormally slow."""
    ratio = slowness_ratio(runs)
    if ratio is None:
        return 0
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
        dict with "score" (int 0-100), "level", "runs_analyzed"
        and "reasons" (list of sentences explaining the score).
    """
    if not runs:
        return {"score": NO_RUNS_SCORE, "level": "unknown", "runs_analyzed": 0,
                "reasons": ["No runs recorded yet: risk is unknown"]}

    recent = runs[-MAX_RUNS:]
    reasons = []

    # Rule 1: failure rate
    rate = failure_rate(recent)
    failure_points = rate * FAILURE_RATE_WEIGHT
    if rate > 0:
        failed = sum(1 for run in recent if run["status"] == "failed")
        reasons.append(f"{failed}/{len(recent)} recent runs failed (+{round(failure_points)})")

    # Rule 2: last run failed
    last_failed_points = LAST_RUN_FAILED_POINTS if recent[-1]["status"] == "failed" else 0
    if last_failed_points:
        reasons.append(f"Last run failed (+{last_failed_points})")

    # Rule 3: abnormal slowness
    slow_points = slowness_points(recent)
    if slow_points:
        ratio = slowness_ratio(recent)
        reasons.append(f"Last run {ratio:.1f}x slower than average (+{slow_points})")

    if not reasons:
        reasons.append("All recent runs succeeded with a stable duration")

    score = failure_points + last_failed_points + slow_points
    score = round(min(score, 100))  # keep the score between 0 and 100
    return {"score": score, "level": risk_level(score),
            "runs_analyzed": len(recent), "reasons": reasons}
