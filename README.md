# Pipeline Monitor

> A web platform to track data pipelines (ETL/ELT jobs), log their runs, and flag the ones most likely to fail.

Federated project — IRM 2, Semester 1 — École Polytechnique Internationale (Tunis).

## Problem

Data teams run many pipelines every day (e.g. MySQL → Snowflake, API → PostgreSQL).
When one of them fails or becomes slow, dashboards and reports silently break.
**Pipeline Monitor** gives a single place to register pipelines, record their runs,
and compute a **risk score** that highlights the pipelines that need attention.

## Main features

- Register, view, edit and delete pipelines (full CRUD)
- Record pipeline runs (status, duration, rows processed)
- Compute a **risk score (0–100)** per pipeline from its recent runs
- Dashboard listing pipelines sorted by risk

## Architecture (3-tier)

```
Browser
   │ HTTP
   ▼
Frontend  (React)
   │ REST API (JSON)
   ▼
Backend   (FastAPI) ──► Scoring service (Python)
   │ SQL
   ▼
Database  (PostgreSQL)
```

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React |
| Backend | FastAPI (Python) |
| Database | PostgreSQL |
| Scoring service | Python |
| Containers | Docker + Docker Compose |
| Versioning | Git + GitHub |

## Project structure

```
pipeline-monitor/
├── backend/            # FastAPI application + scoring service + tests
├── frontend/           # React application
├── database/           # SQL initialization scripts
├── docs/               # Project charter, backlog, data model
├── docker-compose.yml  # Runs the whole stack
├── .env.example        # Environment variables template
└── README.md
```

## Getting started

> Coming soon: the whole application will start with a single command:
>
> ```bash
> docker compose up --build
> ```

## Documentation

- [Project charter](docs/project-charter.md)
- [MoSCoW backlog](docs/moscow-backlog.md)

## Author

**Azza Ghanmi** — Data Engineering Student
