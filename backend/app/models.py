"""ORM models: Python classes mapped to the database tables."""

from datetime import datetime, timezone

from sqlalchemy import ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now():
    """Current UTC time without timezone info (matches the TIMESTAMP columns)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Pipeline(Base):
    __tablename__ = "pipelines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    source: Mapped[str] = mapped_column(String(100), nullable=False)
    target: Mapped[str] = mapped_column(String(100), nullable=False)
    schedule: Mapped[str] = mapped_column(String(20), nullable=False, default="daily")
    owner: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    # One pipeline has many runs; deleting a pipeline deletes its runs
    runs: Mapped[list["Run"]] = relationship(
        back_populates="pipeline",
        cascade="all, delete-orphan",
        order_by="Run.started_at",
    )


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pipeline_id: Mapped[int] = mapped_column(
        ForeignKey("pipelines.id", ondelete="CASCADE"), nullable=False
    )
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False)
    rows_processed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    pipeline: Mapped[Pipeline] = relationship(back_populates="runs")
