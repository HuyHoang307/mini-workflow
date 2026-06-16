"""SQLModel database models."""

from datetime import UTC, datetime
from enum import Enum
from typing import Any, Optional

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    """Return a timezone-aware UTC datetime (avoiding the deprecated utcnow())."""
    return datetime.now(UTC)


class WorkflowStatus(str, Enum):
    """Lifecycle status of a workflow."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Workflow(SQLModel, table=True):
    """A workflow entity persisted in the database."""

    __tablename__ = "workflows"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, min_length=1, max_length=200)
    description: str = Field(default="", max_length=1000)
    graph_definition: dict[str, Any] = Field(
        default={},
        sa_column=Column(JSON, nullable=False),
    )
    is_built: bool = Field(default=False)
    status: WorkflowStatus = Field(
        default=WorkflowStatus.PENDING,
        index=True,
    )
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
