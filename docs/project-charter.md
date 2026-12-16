# Project Charter — Pipeline Monitor

## 1. One-sentence pitch

A web application to track data pipelines, record their runs, and spot the ones most likely to fail.

## 2. Context and problem

In a data team, pipelines move data from sources (databases, APIs, files) to targets
(data warehouses, dashboards). When a pipeline fails or slows down, nobody notices
until a report is wrong. There is no simple, central view of pipeline health.

## 3. Target users

| User | Need |
|---|---|
| Data engineer | Register pipelines and see which ones are failing |
| Data team lead | Get a quick overview of pipeline health |

## 4. Objectives

- Centralize the list of data pipelines in one place
- Keep a history of every pipeline run
- Compute a risk score to prioritize maintenance

## 5. Scope

### In scope
- CRUD on pipelines
- Recording runs for a pipeline
- Rule-based risk score (0–100)
- Web dashboard

### Out of scope
- Actually executing pipelines (no real ETL engine)
- User accounts and authentication
- Real-time alerts (email, Slack)

## 6. Data model (first draft)

```
PIPELINE (1) ────────< (N) RUN
- id                     - id
- name                   - pipeline_id
- source                 - started_at
- target                 - duration_seconds
- schedule               - status (success / failed)
- owner                  - rows_processed
- created_at
```

## 7. Technical architecture

| Layer | Technology |
|---|---|
| Frontend | React |
| Backend | FastAPI (Python) |
| Database | PostgreSQL |
| Scoring service | Python |
| Containers | Docker Compose |

## 8. Planning

| Session | Deliverable |
|---|---|
| S1 | Project charter, MoSCoW backlog, GitHub repository |
| S2 | Data model, PostgreSQL running in Docker |
| S3 | Risk scoring service + unit tests |
| S4 | REST API (CRUD) documented with Swagger |
| S5 | React interface consuming the API |
| S6 | Tests, Git branches, Pull Requests |
| S7 | Full Docker Compose stack + final presentation |

## 9. Risks

| Risk | Mitigation |
|---|---|
| Limited time | Keep scope small, follow the MoSCoW priorities |
| New technologies (FastAPI, React) | Use the course templates, step by step |
| Limited RAM (8 GB) for Docker | Use lightweight images (alpine / slim) |
