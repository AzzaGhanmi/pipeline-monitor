"""Unit tests for the risk scoring service."""

from app.scoring import compute_risk_score, failure_rate, risk_level


def run(status, duration):
    """Small helper to build a run quickly."""
    return {"status": status, "duration_seconds": duration}


# ---------- failure_rate ----------

def test_failure_rate_no_runs_is_zero():
    assert failure_rate([]) == 0.0


def test_failure_rate_half_failed():
    runs = [run("success", 60), run("failed", 60)]
    assert failure_rate(runs) == 0.5


# ---------- risk_level ----------

def test_risk_levels_boundaries():
    assert risk_level(0) == "low"
    assert risk_level(29) == "low"
    assert risk_level(30) == "medium"
    assert risk_level(59) == "medium"
    assert risk_level(60) == "high"


# ---------- compute_risk_score (demo data scenarios) ----------

def test_no_runs_gives_unknown():
    result = compute_risk_score([])
    assert result["score"] == 50
    assert result["level"] == "unknown"
    assert result["runs_analyzed"] == 0


def test_healthy_pipeline_is_low_risk():
    # sales_daily_load: always successful, stable duration
    runs = [run("success", 310), run("success", 295), run("success", 305)]
    result = compute_risk_score(runs)
    assert result["score"] == 0
    assert result["level"] == "low"


def test_unstable_pipeline_is_medium_risk():
    # crm_customers_sync: 2 failures out of 4 runs
    runs = [run("success", 60), run("failed", 180),
            run("failed", 175), run("success", 65)]
    result = compute_risk_score(runs)
    assert result["score"] == 30
    assert result["level"] == "medium"


def test_slow_pipeline_is_medium_risk():
    # web_logs_ingestion: last run is 600s vs 180s on average
    runs = [run("success", 120), run("success", 240), run("success", 600)]
    result = compute_risk_score(runs)
    assert result["score"] == 35
    assert result["level"] == "medium"


def test_always_failing_pipeline_is_high_risk():
    runs = [run("failed", 100)] * 5
    result = compute_risk_score(runs)
    assert result["score"] == 75  # 60 (failure rate) + 15 (last failed)
    assert result["level"] == "high"


def test_score_never_exceeds_100():
    runs = [run("failed", 10)] * 9 + [run("failed", 1000)]
    assert compute_risk_score(runs)["score"] == 100


def test_only_last_10_runs_are_used():
    old_failures = [run("failed", 60)] * 20
    recent_successes = [run("success", 60)] * 10
    result = compute_risk_score(old_failures + recent_successes)
    assert result["runs_analyzed"] == 10
    assert result["score"] == 0


# ---------- reasons (explanation of the score) ----------

def test_reasons_explain_each_rule():
    runs = [run("success", 100), run("failed", 100), run("failed", 300)]
    reasons = compute_risk_score(runs)["reasons"]
    assert reasons == [
        "2/3 recent runs failed (+40)",
        "Last run failed (+15)",
        "Last run 3.0x slower than average (+35)",
    ]


def test_reasons_for_healthy_pipeline():
    runs = [run("success", 100), run("success", 100)]
    assert compute_risk_score(runs)["reasons"] == [
        "All recent runs succeeded with a stable duration"
    ]
