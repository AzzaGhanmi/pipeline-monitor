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
-- 6 pipelines with different health profiles
INSERT INTO pipelines (name, source, target, schedule, owner) VALUES
    ('sales_daily_load',      'MySQL',            'Snowflake',  'daily',   'Azza'),
    ('crm_customers_sync',    'Salesforce API',   'PostgreSQL', 'hourly',  'Azza'),
    ('web_logs_ingestion',    'S3 (JSON files)',  'BigQuery',   'hourly',  'Data Team'),
    ('finance_monthly_kpi',   'Excel files',      'Power BI',   'monthly', 'Finance Team'),
    ('inventory_api_extract', 'Inventory REST API','PostgreSQL','hourly',  'Data Team'),
    ('hr_employees_dbt',      'PostgreSQL',       'Snowflake (dbt)', 'daily', 'Azza');

INSERT INTO runs (pipeline_id, started_at, duration_seconds, status, rows_processed) VALUES
    -- 1. sales_daily_load: healthy and stable -> low
    (1, NOW() - INTERVAL '8 days', 300, 'success', 118000),
    (1, NOW() - INTERVAL '7 days', 310, 'success', 119200),
    (1, NOW() - INTERVAL '6 days', 295, 'success', 117800),
    (1, NOW() - INTERVAL '5 days', 305, 'success', 120500),
    (1, NOW() - INTERVAL '4 days', 298, 'success', 121000),
    (1, NOW() - INTERVAL '3 days', 310, 'success', 120000),
    (1, NOW() - INTERVAL '2 days', 295, 'success', 118500),
    (1, NOW() - INTERVAL '1 day',  305, 'success', 121300),
    -- 2. crm_customers_sync: unstable -> medium
    (2, NOW() - INTERVAL '8 hours',  62, 'success', 5100),
    (2, NOW() - INTERVAL '7 hours',  58, 'success', 4950),
    (2, NOW() - INTERVAL '6 hours', 180, 'failed',  0),
    (2, NOW() - INTERVAL '5 hours',  61, 'success', 5020),
    (2, NOW() - INTERVAL '4 hours',  60, 'success', 5000),
    (2, NOW() - INTERVAL '3 hours', 180, 'failed',  0),
    (2, NOW() - INTERVAL '2 hours',  65, 'success', 4900),
    (2, NOW() - INTERVAL '1 hour',  175, 'failed',  0),
    -- 3. web_logs_ingestion: always successful but getting slower -> medium
    (3, NOW() - INTERVAL '7 hours', 120, 'success', 80000),
    (3, NOW() - INTERVAL '6 hours', 125, 'success', 80500),
    (3, NOW() - INTERVAL '5 hours', 130, 'success', 79800),
    (3, NOW() - INTERVAL '4 hours', 150, 'success', 81200),
    (3, NOW() - INTERVAL '3 hours', 170, 'success', 80900),
    (3, NOW() - INTERVAL '2 hours', 240, 'success', 79000),
    (3, NOW() - INTERVAL '1 hour',  600, 'success', 81000),
    -- 4. finance_monthly_kpi: never run -> unknown
    -- 5. inventory_api_extract: failing most of the time -> high
    (5, NOW() - INTERVAL '7 hours',  45, 'success', 2300),
    (5, NOW() - INTERVAL '6 hours',  30, 'failed',  0),
    (5, NOW() - INTERVAL '5 hours',  29, 'failed',  0),
    (5, NOW() - INTERVAL '4 hours',  31, 'failed',  0),
    (5, NOW() - INTERVAL '3 hours',  29, 'failed',  0),
    (5, NOW() - INTERVAL '2 hours',  30, 'failed',  0),
    (5, NOW() - INTERVAL '1 hour',   32, 'failed',  0),
    -- 6. hr_employees_dbt: one old failure, healthy since -> low
    (6, NOW() - INTERVAL '6 days', 140, 'failed',  0),
    (6, NOW() - INTERVAL '5 days', 132, 'success', 950),
    (6, NOW() - INTERVAL '4 days', 128, 'success', 952),
    (6, NOW() - INTERVAL '3 days', 135, 'success', 955),
    (6, NOW() - INTERVAL '2 days', 130, 'success', 958),
    (6, NOW() - INTERVAL '1 day',  129, 'success', 960);
