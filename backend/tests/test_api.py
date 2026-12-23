"""Integration tests for the REST API, using an in-memory SQLite database."""

import os

os.environ["DATABASE_URL"] = "sqlite://"  # must be set before importing the app

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSession = sessionmaker(bind=engine, autoflush=False)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def fresh_database():
    """Start every test with empty tables."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


client = TestClient(app)

PIPELINE = {
    "name": "sales_daily_load",
    "source": "MySQL",
    "target": "Snowflake",
    "schedule": "daily",
    "owner": "Azza",
}


def create_pipeline(**overrides):
    response = client.post("/pipelines", json={**PIPELINE, **overrides})
    assert response.status_code == 201
    return response.json()


# ---------- Health ----------

def test_health():
    assert client.get("/health").json() == {"status": "ok"}


# ---------- CRUD ----------

def test_create_pipeline_returns_201_and_unknown_risk():
    body = create_pipeline()
    assert body["name"] == "sales_daily_load"
    assert body["risk"]["level"] == "unknown"


def test_create_duplicate_name_returns_409():
    create_pipeline()
    response = client.post("/pipelines", json=PIPELINE)
    assert response.status_code == 409


def test_create_invalid_schedule_returns_422():
    response = client.post("/pipelines", json={**PIPELINE, "schedule": "yearly"})
    assert response.status_code == 422


def test_list_pipelines():
    create_pipeline(name="a_pipeline")
    create_pipeline(name="b_pipeline")
    names = [p["name"] for p in client.get("/pipelines").json()]
    assert names == ["a_pipeline", "b_pipeline"]


def test_get_unknown_pipeline_returns_404():
    assert client.get("/pipelines/999").status_code == 404


def test_update_pipeline():
    pipeline = create_pipeline()
    response = client.put(f"/pipelines/{pipeline['id']}", json={"owner": "Data Team"})
    assert response.status_code == 200
    assert response.json()["owner"] == "Data Team"
    assert response.json()["source"] == "MySQL"  # unchanged


def test_delete_pipeline():
    pipeline = create_pipeline()
    assert client.delete(f"/pipelines/{pipeline['id']}").status_code == 204
    assert client.get(f"/pipelines/{pipeline['id']}").status_code == 404


# ---------- Runs and risk ----------

def test_add_run_and_list_runs():
    pipeline = create_pipeline()
    response = client.post(
        f"/pipelines/{pipeline['id']}/runs",
        json={"status": "success", "duration_seconds": 300, "rows_processed": 1000},
    )
    assert response.status_code == 201
    runs = client.get(f"/pipelines/{pipeline['id']}/runs").json()
    assert len(runs) == 1
    assert runs[0]["status"] == "success"


def test_invalid_run_status_returns_422():
    pipeline = create_pipeline()
    response = client.post(
        f"/pipelines/{pipeline['id']}/runs",
        json={"status": "maybe", "duration_seconds": 10},
    )
    assert response.status_code == 422


def test_risk_is_high_when_runs_keep_failing():
    pipeline = create_pipeline()
    for _ in range(3):
        client.post(f"/pipelines/{pipeline['id']}/runs",
                    json={"status": "failed", "duration_seconds": 100})
    risk = client.get(f"/pipelines/{pipeline['id']}/risk").json()
    assert risk["score"] == 75
    assert risk["level"] == "high"


def test_list_sorted_by_risk():
    healthy = create_pipeline(name="healthy")
    failing = create_pipeline(name="failing")
    client.post(f"/pipelines/{healthy['id']}/runs",
                json={"status": "success", "duration_seconds": 60})
    client.post(f"/pipelines/{failing['id']}/runs",
                json={"status": "failed", "duration_seconds": 60})
    names = [p["name"] for p in client.get("/pipelines?sort_by=risk").json()]
    assert names == ["failing", "healthy"]


def test_deleting_pipeline_deletes_its_runs():
    pipeline = create_pipeline()
    client.post(f"/pipelines/{pipeline['id']}/runs",
                json={"status": "success", "duration_seconds": 60})
    client.delete(f"/pipelines/{pipeline['id']}")
    recreated = create_pipeline()
    assert client.get(f"/pipelines/{recreated['id']}/runs").json() == []


def test_pipeline_stats_are_computed():
    pipeline = create_pipeline()
    client.post(f"/pipelines/{pipeline['id']}/runs", json={"status": "success", "duration_seconds": 100})
    client.post(f"/pipelines/{pipeline['id']}/runs", json={"status": "failed", "duration_seconds": 300})
    stats = client.get(f"/pipelines/{pipeline['id']}").json()["stats"]
    assert stats["total_runs"] == 2
    assert stats["success_rate"] == 50.0
    assert stats["avg_duration_seconds"] == 200.0
    assert stats["last_status"] == "failed"
