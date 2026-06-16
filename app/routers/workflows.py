"""CRUD endpoints for the Workflow resource."""

from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlmodel import Session, select

from app.database import get_session
from app.graph_cache import cache_graph, get_cached_graph
from app.langgraph_builder import BuildError, ValidationError, build_graph
from app.models import Workflow, WorkflowStatus


def _utcnow() -> datetime:
    """Return a timezone-aware UTC datetime."""
    return datetime.now(UTC)


class WorkflowCreateRequest(BaseModel):
    """Request body for creating a workflow with graph definition."""

    name: str
    description: str = ""
    graph_definition: dict[str, Any]


router = APIRouter(prefix="/workflows", tags=["workflows"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.post("/", response_model=Workflow, status_code=status.HTTP_201_CREATED)
def create_workflow(
    request: WorkflowCreateRequest,
    session: SessionDep,
) -> Workflow:
    """Create a new workflow, build graph, and cache it."""
    # Validate graph_definition has required keys
    if "nodes" not in request.graph_definition or "edges" not in request.graph_definition:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="graph_definition must have 'nodes' and 'edges' keys",
        )

    # Build the graph first to catch validation errors
    try:
        compiled_graph = build_graph(request.graph_definition)
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid graph definition: {exc}",
        ) from exc
    except BuildError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Build failed: {exc}",
        ) from exc

    # Create workflow in database
    workflow = Workflow(
        name=request.name,
        description=request.description,
        graph_definition=request.graph_definition,
        is_built=True,
        status=WorkflowStatus.PENDING,
    )
    workflow.created_at = _utcnow()
    workflow.updated_at = workflow.created_at
    session.add(workflow)
    session.commit()
    session.refresh(workflow)

    # Cache the compiled graph
    cache_graph(workflow.id, compiled_graph)

    return workflow


@router.get("/", response_model=list[Workflow])
def list_workflows(
    session: SessionDep,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status_filter: WorkflowStatus | None = Query(
        default=None,
        alias="status",
    ),
) -> list[Workflow]:
    """List workflows with pagination and optional status filter."""
    statement = select(Workflow)
    if status_filter is not None:
        statement = statement.where(Workflow.status == status_filter)
    statement = statement.offset(offset).limit(limit)
    return list(session.exec(statement).all())


@router.get("/{workflow_id}", response_model=Workflow)
def get_workflow(workflow_id: int, session: SessionDep) -> Workflow:
    """Retrieve a single workflow by ID."""
    workflow = session.get(Workflow, workflow_id)
    if workflow is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow {workflow_id} not found",
        )
    return workflow


@router.patch("/{workflow_id}", response_model=Workflow)
def update_workflow(
    workflow_id: int,
    workflow_update: Workflow,
    session: SessionDep,
) -> Workflow:
    """Update an existing workflow (partial-style: any set field is applied)."""
    db_workflow = session.get(Workflow, workflow_id)
    if db_workflow is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow {workflow_id} not found",
        )

    update_data = workflow_update.model_dump(exclude_unset=True)
    # Protect immutable / auto-managed fields.
    for protected in ("id", "created_at"):
        update_data.pop(protected, None)

    for key, value in update_data.items():
        setattr(db_workflow, key, value)
    db_workflow.updated_at = _utcnow()

    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(workflow_id: int, session: SessionDep) -> None:
    """Delete a workflow by ID."""
    workflow = session.get(Workflow, workflow_id)
    if workflow is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow {workflow_id} not found",
        )
    session.delete(workflow)
    session.commit()
