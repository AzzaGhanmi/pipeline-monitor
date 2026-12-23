# Data Model — Pipeline Monitor

## Entity-relationship diagram

```
┌──────────────────────────┐            ┌──────────────────────────┐
│ pipelines                │ 1        N │ runs                     │
│──────────────────────────│────────────│──────────────────────────│
│ PK id          SERIAL    │            │ PK id            SERIAL  │
│    name        VARCHAR   │◄───────────│ FK pipeline_id   INTEGER │
│    source      VARCHAR   │            │    started_at    TIMESTAMP│
│    target      VARCHAR   │            │    duration_seconds INT  │
│    schedule    VARCHAR   │            │    status        VARCHAR │
│    owner       VARCHAR   │            │    rows_processed INT    │
│    created_at  TIMESTAMP │            └──────────────────────────┘
└──────────────────────────┘
```

**Relationship:** one pipeline has many runs; one run belongs to exactly one pipeline.
Deleting a pipeline deletes its runs (`ON DELETE CASCADE`).

## Table `pipelines`

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | SERIAL | PRIMARY KEY | Unique identifier |
| name | VARCHAR(100) | NOT NULL, UNIQUE | Pipeline name |
| source | VARCHAR(100) | NOT NULL | Where data comes from |
| target | VARCHAR(100) | NOT NULL | Where data goes |
| schedule | VARCHAR(20) | hourly / daily / weekly / monthly | Run frequency |
| owner | VARCHAR(100) | NOT NULL | Person or team responsible |
| created_at | TIMESTAMP | default now | Creation date |

## Table `runs`

| Column | Type | Constraints | Description |
|---|---|---|---|
| id | SERIAL | PRIMARY KEY | Unique identifier |
| pipeline_id | INTEGER | FOREIGN KEY → pipelines(id) | Pipeline that was run |
| started_at | TIMESTAMP | default now | Start time |
| duration_seconds | INTEGER | ≥ 0 | Execution time |
| status | VARCHAR(10) | success / failed | Result |
| rows_processed | INTEGER | ≥ 0 | Number of rows moved |

## Index

`idx_runs_pipeline_started (pipeline_id, started_at DESC)` — speeds up reading the
latest runs of a pipeline, which the risk scoring service needs.

## Demo data

6 pipelines with different health profiles: healthy, unstable (failures),
getting slower, never run, failing most of the time, and recovered after an old failure.
