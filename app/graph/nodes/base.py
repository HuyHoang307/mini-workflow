"""Base node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from app.nodes.base import NodeType

# Registry of node type -> builder function
_NODE_BUILDERS: dict[str, Callable] = {}


def register_node_builder(node_type: str):
    """Decorator to register a node builder function."""

    def decorator(fn: Callable) -> Callable:
        _NODE_BUILDERS[node_type] = fn
        return fn

    return decorator


def build_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build a LangGraph node function from a node definition.

    Args:
        node_def: the node definition dict
        all_node_defs: all node definitions in the graph (for cross-reference)
        max_retries: max retry attempts
        retry_delay: delay between retries in seconds

    Returns:
        A node function that takes state and returns state
    """
    node_type = node_def.get("type", "llm")
    builder = _NODE_BUILDERS.get(node_type)

    if builder is None:
        # Fallback: passthrough
        def passthrough_node_fn(state: dict) -> dict:
            return state

        return passthrough_node_fn

    return builder(node_def, all_node_defs, max_retries, retry_delay)


# Alias for convenience
NodeBuilder = build_node
