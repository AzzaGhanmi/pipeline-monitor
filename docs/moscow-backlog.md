# MoSCoW Backlog — Pipeline Monitor

MoSCoW = **M**ust have, **S**hould have, **C**ould have, **W**on't have (this time).

## Must have (the project fails without these)

| ID | User story | Session |
|---|---|---|
| M1 | As a data engineer, I can create a pipeline (name, source, target, schedule, owner) | S4–S5 |
| M2 | As a data engineer, I can see the list of all pipelines | S4–S5 |
| M3 | As a data engineer, I can edit a pipeline | S4–S5 |
| M4 | As a data engineer, I can delete a pipeline | S4–S5 |
| M5 | As a data engineer, I can record a run for a pipeline (status, duration, rows) | S4 |
| M6 | The whole application starts with `docker compose up --build` | S7 |

## Should have (important, but not blocking)

| ID | User story | Session |
|---|---|---|
| S1 | As a data engineer, I see a risk score (0–100) for each pipeline | S3 |
| S2 | As a team lead, I see pipelines sorted by risk on a dashboard | S5 |
| S3 | As a data engineer, I can see the run history of a pipeline | S5 |

## Could have (nice to have if time allows)

| ID | User story |
|---|---|
| C1 | Filter pipelines by owner or status |
| C2 | Chart of run durations over time |
| C3 | Seed script with demo data |

## Won't have (this semester)

| ID | Item |
|---|---|
| W1 | User authentication |
| W2 | Real pipeline execution |
| W3 | Email / Slack alerts |
