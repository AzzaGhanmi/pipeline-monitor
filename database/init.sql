-- =====================================================
-- Pipeline Monitor — database initialization
-- Runs automatically the first time the PostgreSQL
-- container starts (empty volume only).
-- =====================================================

-- ---------- Table 1: pipelines ----------
-- One row = one data pipeline (e.g. MySQL -> Snowflake)
CREATE TABLE IF NOT EXISTS pipelines (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    source      VARCHAR(100) NOT NULL,
    target      VARCHAR(100) NOT NULL,
    schedule    VARCHAR(20)  NOT NULL DEFAULT 'daily'
                CHECK (schedule IN ('hourly', 'daily', 'weekly', 'monthly')),
    owner       VARCHAR(100) NOT NULL,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ---------- Table 2: runs ----------
-- One row = one execution of a pipeline
CREATE TABLE IF NOT EXISTS runs (
    id                SERIAL PRIMARY KEY,
    pipeline_id       INTEGER   NOT NULL
                      REFERENCES pipelines(id) ON DELETE CASCADE,
    started_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    duration_seconds  INTEGER   NOT NULL CHECK (duration_seconds >= 0),
    status            VARCHAR(10) NOT NULL
                      CHECK (status IN ('success', 'failed')),
    rows_processed    INTEGER   NOT NULL DEFAULT 0 CHECK (rows_processed >= 0)
);

-- Speeds up "get the runs of pipeline X, newest first"
CREATE INDEX IF NOT EXISTS idx_runs_pipeline_started
    ON runs (pipeline_id, started_at DESC);

-- ---------- Demo data ----------
INSERT INTO pipelines (name, source, target, schedule, owner) VALUES
    ('sales_daily_load',    'MySQL',          'Snowflake',  'daily',  'Azza'),
    ('crm_customers_sync',  'Salesforce API', 'PostgreSQL', 'hourly', 'Azza'),
    ('web_logs_ingestion',  'S3 (JSON files)', 'BigQuery',  'hourly', 'Data Team'),
    ('finance_monthly_kpi', 'Excel files',    'Power BI',   'monthly','Finance Team');

INSERT INTO runs (pipeline_id, started_at, duration_seconds, status, rows_processed) VALUES
    -- sales_daily_load: healthy
    (1, NOW() - INTERVAL '3 days', 310, 'success', 120000),
    (1, NOW() - INTERVAL '2 days', 295, 'success', 118500),
    (1, NOW() - INTERVAL '1 day',  305, 'success', 121300),
    -- crm_customers_sync: unstable
    (2, NOW() - INTERVAL '4 hours',  60, 'success', 5000),
    (2, NOW() - INTERVAL '3 hours', 180, 'failed',  0),
    (2, NOW() - INTERVAL '2 hours', 175, 'failed',  0),
    (2, NOW() - INTERVAL '1 hour',   65, 'success', 4900),
    -- web_logs_ingestion: getting slower
    (3, NOW() - INTERVAL '3 hours', 120, 'success', 80000),
    (3, NOW() - INTERVAL '2 hours', 240, 'success', 79000),
    (3, NOW() - INTERVAL '1 hour',  600, 'success', 81000);
    -- finance_monthly_kpi: no runs yet
