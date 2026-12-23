"""Pipeline Monitor REST API (FastAPI)."""

import os
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Pipeline, Run
from app.schemas import (
    PipelineCreate,
    PipelineRead,
    PipelineUpdate,
    PipelineWithRisk,
    RiskScore,
    RunCreate,
    RunStats,
    RunRead,
)
from app.scoring import compute_risk_score

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables if they do not exist (already done by init.sql in Docker)."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Pipeline Monitor API",
    description="Track data pipelines, record their runs and compute a risk score.",
    version="1.0.0",
)

# Allow the React frontend (another origin) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Helpers ----------

def get_pipeline_or_404(db: Session, pipeline_id: int) -> Pipeline:
    pipeline = db.get(Pipeline, pipeline_id)
    if pipeline is None:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return pipeline


def risk_of(pipeline: Pipeline) -> dict:
    """Convert the pipeline runs to dicts and call the scoring service."""
    runs = [
        {"status": run.status, "duration_seconds": run.duration_seconds}
        for run in sorted(pipeline.runs, key=lambda r: r.started_at)
    ]
    return compute_risk_score(runs)


def stats_of(pipeline: Pipeline) -> RunStats:
    """Simple statistics on all the runs of a pipeline."""
    runs = sorted(pipeline.runs, key=lambda r: r.started_at)
    if not runs:
        return RunStats(total_runs=0)
    successes = sum(1 for r in runs if r.status == "success")
    return RunStats(
        total_runs=len(runs),
        success_rate=round(100 * successes / len(runs), 1),
        avg_duration_seconds=round(sum(r.duration_seconds for r in runs) / len(runs), 1),
        last_run_at=runs[-1].started_at,
        last_status=runs[-1].status,
    )


def with_risk(pipeline: Pipeline) -> PipelineWithRisk:
    data = PipelineRead.model_validate(pipeline).model_dump()
    return PipelineWithRisk(**data, risk=RiskScore(**risk_of(pipeline)), stats=stats_of(pipeline))


# ---------- Health ----------

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


# ---------- Pipelines (CRUD) ----------

@app.get("/pipelines", response_model=list[PipelineWithRisk], tags=["pipelines"])
def list_pipelines(sort_by: Literal["name", "risk"] = "name", db: Session = Depends(get_db)):
    pipelines = db.scalars(select(Pipeline).order_by(Pipeline.name)).all()
    result = [with_risk(p) for p in pipelines]
    if sort_by == "risk":
        result.sort(key=lambda p: p.risk.score, reverse=True)
    return result


@app.post("/pipelines", response_model=PipelineWithRisk,
          status_code=status.HTTP_201_CREATED, tags=["pipelines"])
def create_pipeline(payload: PipelineCreate, db: Session = Depends(get_db)):
    pipeline = Pipeline(**payload.model_dump())
    db.add(pipeline)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A pipeline with this name already exists")
    db.refresh(pipeline)
    return with_risk(pipeline)


@app.get("/pipelines/{pipeline_id}", response_model=PipelineWithRisk, tags=["pipelines"])
def get_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    return with_risk(get_pipeline_or_404(db, pipeline_id))


@app.put("/pipelines/{pipeline_id}", response_model=PipelineWithRisk, tags=["pipelines"])
def update_pipeline(pipeline_id: int, payload: PipelineUpdate, db: Session = Depends(get_db)):
    pipeline = get_pipeline_or_404(db, pipeline_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(pipeline, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A pipeline with this name already exists")
    db.refresh(pipeline)
    return with_risk(pipeline)


@app.delete("/pipelines/{pipeline_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["pipelines"])
def delete_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    pipeline = get_pipeline_or_404(db, pipeline_id)
    db.delete(pipeline)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------- Runs ----------

@app.get("/pipelines/{pipeline_id}/runs", response_model=list[RunRead], tags=["runs"])
def list_runs(pipeline_id: int, db: Session = Depends(get_db)):
    get_pipeline_or_404(db, pipeline_id)
    return db.scalars(
        select(Run).where(Run.pipeline_id == pipeline_id).order_by(Run.started_at.desc())
    ).all()


@app.post("/pipelines/{pipeline_id}/runs", response_model=RunRead,
          status_code=status.HTTP_201_CREATED, tags=["runs"])
def create_run(pipeline_id: int, payload: RunCreate, db: Session = Depends(get_db)):
    get_pipeline_or_404(db, pipeline_id)
    data = payload.model_dump(exclude_none=True)
    run = Run(pipeline_id=pipeline_id, **data)
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


# ---------- Risk ----------

@app.get("/pipelines/{pipeline_id}/risk", response_model=RiskScore, tags=["risk"])
def get_risk(pipeline_id: int, db: Session = Depends(get_db)):
    return risk_of(get_pipeline_or_404(db, pipeline_id))
