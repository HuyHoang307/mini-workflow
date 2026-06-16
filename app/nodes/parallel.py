"""Parallel node definition."""

from pydantic import BaseModel, Field

from app.nodes.base import NodeConfig, NodeOutput


class ParallelBranch(BaseModel):
    """A single branch in a parallel node."""

    nodes: list[dict] = Field(
        default_factory=list,
        description="List of node definitions within this branch",
    )
    edges: list[dict] = Field(
        default_factory=list,
        description="List of edge definitions within this branch",
    )


class ParallelConfig(NodeConfig):
    """Config for Parallel node.

    Container node that executes multiple branches concurrently.
    Builder uses LangGraph Send API for fan-out.
    Each branch writes to a separate state key.
    A synthetic join node merges outputs at the end.
    """

    type: str = "parallel"
    body: dict[str, list[ParallelBranch]] = Field(
        description="Container for branches list. Key is 'branches'.",
    )
    join_key: str = Field(
        default="__parallel_outputs",
        description="State key where join node collects all branch outputs",
    )


class ParallelOutput(NodeOutput):
    """Output from Parallel node."""

    branch_outputs: dict[int, dict] = Field(
        description="Mapping of branch index to its output dict",
    )
    branches_completed: int = Field(description="Number of branches that completed successfully")
    branches_failed: int = Field(description="Number of branches that failed")
    joined_state: dict = Field(description="Merged state after join node executes")
