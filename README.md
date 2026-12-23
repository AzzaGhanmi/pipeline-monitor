# Pipeline Monitor

> A web platform to track data pipelines (ETL/ELT jobs), log their runs, and flag the ones most likely to fail.

Federated project — IRM 2, Semester 1 — École Polytechnique Internationale (Tunis).

![Pipeline Monitor dashboard](docs/screenshots/dashboard.png)

## Problem

Data teams run many pipelines every day (e.g. MySQL → Snowflake, API → PostgreSQL).
When one of them fails or becomes slow, dashboards and reports silently break.
**Pipeline Monitor** gives a single place to register pipelines, record their runs,
and compute a **risk score** that highlights the pipelines that need attention.

## Features

- Create, view, edit and delete pipelines (full CRUD)
- Record pipeline runs (status, duration, rows processed) and see their history
- **Risk score (0–100)** per pipeline, computed from its last 10 runs
- **Explainable score**: each pipeline shows *why* it got its score
- Dashboard with KPIs, success rate, last run, and a run-duration chart
- Search and filter by risk level (low / medium / high / unknown)
- Interactive API documentation with Swagger

## Architecture (3-tier)

```
Browser
   │ HTTP  (http://localhost:3000)
   ▼
Frontend  React, served by Nginx
   │ /api/*  → REST API (JSON)
   ▼
Backend   FastAPI ──► Risk scoring service (Python)
   │ SQL (SQLAlchemy + psycopg)
   ▼
Database  PostgreSQL 16
```

Each layer runs in its own Docker container, orchestrated by Docker Compose.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite, served by Nginx |
| Backend | FastAPI, SQLAlchemy 2, Pydantic |
| Database | PostgreSQL 16 |
| Scoring service | Python (rule-based) |
| Tests | pytest (26 tests) |
| Containers | Docker + Docker Compose |
| Versioning | Git + GitHub (feature branches + Pull Requests) |

## Getting started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Git

### Run the application

```bash
git clone https://github.com/AzzaGhanmi/pipeline-monitor.git
cd pipeline-monitor
cp .env.example .env          # then change the password in .env
docker compose up --build
```

| Service | URL |
|---|---|
| Web interface | http://localhost:3000 |
| API documentation (Swagger) | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |

Stop everything with `docker compose down`
(add `-v` to also delete the database data and reload the demo data next time).

## Risk score

The score is computed from the **last 10 runs** of a pipeline:

| Rule | Points |
|---|---|
| Failure rate | up to 60 |
| Last run failed | +15 |
| Last run ≥ 1.5× slower than average | +20 |
| Last run ≥ 2× slower than average | +35 |
| No runs at all | fixed score of 50 (`unknown`) |

Levels: **0–29 low**, **30–59 medium**, **60–100 high**. The score is capped at 100.
Each score comes with a list of **reasons** (e.g. *"3/8 recent runs failed (+22)"*), so users understand it.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/pipelines?sort_by=risk\|name` | List pipelines with their risk score |
| POST | `/pipelines` | Create a pipeline |
| GET | `/pipelines/{id}` | Get one pipeline |
| PUT | `/pipelines/{id}` | Update a pipeline |
| DELETE | `/pipelines/{id}` | Delete a pipeline and its runs |
| GET | `/pipelines/{id}/runs` | List the runs of a pipeline |
| POST | `/pipelines/{id}/runs` | Record a run |
| GET | `/pipelines/{id}/risk` | Get the risk score only |
| GET | `/health` | Health check |

## Tests

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate      # Windows (Git Bash) — use .venv/bin/activate on Linux/macOS
pip install -r requirements-dev.txt
pytest -v
```

- `tests/test_scoring.py` — 12 unit tests of the risk scoring rules
- `tests/test_api.py` — 14 API tests (in-memory SQLite database)

## Project structure

```
pipeline-monitor/
├── backend/
│   ├── app/
│   │   ├── main.py        # API routes
│   │   ├── database.py    # database connection
│   │   ├── models.py      # ORM models (tables)
│   │   ├── schemas.py     # JSON input/output validation
│   │   └── scoring.py     # risk scoring service
│   ├── tests/             # pytest tests
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.jsx        # main page
│   │   ├── api.js         # calls to the REST API
│   │   └── components/    # table, forms, runs panel, duration chart
│   ├── nginx.conf         # serves the app + forwards /api to the backend
│   └── Dockerfile         # multi-stage build (Node → Nginx)
├── database/init.sql      # tables + demo data
├── docs/                  # project charter, backlog, data model
├── .github/               # pull request template
├── docker-compose.yml     # runs the 3 layers
└── .env.example           # environment variables template
```

## Git workflow

- `main` only receives code through **Pull Requests**
- One **feature branch** per session (`feature/database-setup`, `feature/risk-scoring`, ...)
- Atomic commits with prefixes: `feat:`, `fix:`, `docs:`, `test:`, `chore:`

## Documentation

- [Project charter](docs/project-charter.md)
- [MoSCoW backlog](docs/moscow-backlog.md)
- [Data model](docs/data-model.md)

## Author

**Azza Ghanmi** — Data Engineering Student
