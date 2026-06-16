"""Condition node definition."""

from pydantic import BaseModel, Field

from app.nodes.base import NodeConfig, NodeOutput


class ConditionConfig(NodeConfig):
    """Config for Condition node.

    Flow node that evaluates a condition and routes to true/false branch.
    Routes are defined in config, not on edges.
    """

    type: str = "condition"
    routes: dict[str, str] = Field(
        description="Mapping of route name to target node ID. "
        "Must contain 'true' and 'false' keys.",
    )
    expression: str | None = Field(
        default=None,
        description="Optional expression to evaluate. "
        "If None, uses LLM to determine true/false based on state.",
    )
    input_keys: list[str] = Field(
        default_factory=list,
        description="State keys to read as context for evaluation (dot notation)",
    )


class ConditionOutput(NodeOutput):
    """Output from Condition node."""

    result: bool = Field(description="The boolean result of condition evaluation")
    route_taken: str = Field(description="Which route was taken ('true' or 'false')")
    target_node: str = Field(description="Node ID that execution continued to")
