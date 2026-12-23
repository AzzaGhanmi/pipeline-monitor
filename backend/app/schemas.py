"""Pydantic schemas: the shape of the JSON sent to and returned by the API."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Schedule = Literal["hourly", "daily", "weekly", "monthly"]
Status = Literal["success", "failed"]


# ---------- Pipelines ----------

class PipelineCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=100)
    target: str = Field(min_length=1, max_length=100)
    schedule: Schedule = "daily"
    owner: str = Field(min_length=1, max_length=100)


class PipelineUpdate(BaseModel):
    """All fields are optional: only the ones sent are changed."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    source: Optional[str] = Field(default=None, min_length=1, max_length=100)
    target: Optional[str] = Field(default=None, min_length=1, max_length=100)
    schedule: Optional[Schedule] = None
    owner: Optional[str] = Field(default=None, min_length=1, max_length=100)


class RiskScore(BaseModel):
    score: int
    level: str
    runs_analyzed: int
    reasons: list[str] = []


class RunStats(BaseModel):
    total_runs: int
    success_rate: Optional[float] = None       # percentage, None if no runs
    avg_duration_seconds: Optional[float] = None
    last_run_at: Optional[datetime] = None
    last_status: Optional[str] = None


class PipelineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    source: str
    target: str
    schedule: str
    owner: str
    created_at: datetime


class PipelineWithRisk(PipelineRead):
    risk: RiskScore
    stats: RunStats


# ---------- Runs ----------

class RunCreate(BaseModel):
    status: Status
    duration_seconds: int = Field(ge=0)
    rows_processed: int = Field(default=0, ge=0)
    started_at: Optional[datetime] = None


class RunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pipeline_id: int
    started_at: datetime
    duration_seconds: int
    status: str
    rows_processed: int
