"""Loop node definition."""

from pydantic import BaseModel, Field

from app.nodes.base import NodeConfig, NodeOutput


class LoopBody(BaseModel):
    """A loop body contains nodes and edges forming a sub-graph."""

    nodes: list[dict] = Field(
        default_factory=list,
        description="List of node definitions within the loop body",
    )
    edges: list[dict] = Field(
        default_factory=list,
        description="List of edge definitions within the loop body",
    )


class LoopConfig(NodeConfig):
    """Config for Loop node.

    Container node that wraps a sub-graph (loop body).
    Builder automatically adds __loop_entry__ at the start of the body.
    A condition node inside the body acts as the loop guard.
    """

    type: str = "loop"
    body: LoopBody = Field(description="The loop body sub-graph")
    max_iterations: int = Field(
        default=100,
        ge=1,
        description="Max number of loop iterations before forced exit",
    )
    iteration_key: str = Field(
        default="__loop_iterations",
        description="State key to track current iteration count",
    )


class LoopOutput(NodeOutput):
    """Output from Loop node."""

    iterations_completed: int = Field(description="Number of loop iterations executed")
    final_state: dict = Field(description="Final state after loop exits")
    exited_via: str = Field(description="The route taken to exit ('true', 'false', or 'max_iterations')")
