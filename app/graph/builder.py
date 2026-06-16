"""LangGraph builder: converts JSON nodes/edges into an executable CompiledGraph."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable

from langgraph.graph import StateGraph

from app.nodes import NodeType

if TYPE_CHECKING:
    pass


class ValidationError(Exception):
    """Raised when graph_definition JSON is invalid."""


class BuildError(Exception):
    """Raised when graph compilation fails."""


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def _validate_graph_def(graph_def: dict) -> list[dict]:
    """Validate graph definition structure.

    Args:
        graph_def: the raw graph definition dict

    Returns:
        List of node dicts

    Raises:
        ValidationError: if structure is invalid
    """
    if not isinstance(graph_def, dict):
        raise ValidationError("graph_definition must be a dict")

    nodes = graph_def.get("nodes", [])
    edges = graph_def.get("edges", [])

    if not isinstance(nodes, list):
        raise ValidationError("nodes must be a list")
    if not isinstance(edges, list):
        raise ValidationError("edges must be a list")

    node_ids = [n.get("id") for n in nodes]
    if len(node_ids) != len(set(node_ids)):
        raise ValidationError("Duplicate node IDs found")

    valid_ids = set(node_ids)
    for n in nodes:
        if not isinstance(n.get("id"), str):
            raise ValidationError("Node id must be a string")
        if not isinstance(n.get("type"), str):
            raise ValidationError("Node type must be a string")
        if n.get("type") not in [t.value for t in NodeType]:
            raise ValidationError(f"Unknown node type: {n.get('type')}")

    for e in edges:
        if e.get("from") not in valid_ids:
            raise ValidationError(f"Edge references non-existent node: {e.get('from')}")
        if e.get("to") not in valid_ids:
            raise ValidationError(f"Edge references non-existent node: {e.get('to')}")

    return nodes


# ---------------------------------------------------------------------------
# Internal graph builder
# ---------------------------------------------------------------------------


def _build_graph_impl(
    nodes: list[dict],
    edges: list[dict],
    is_subgraph: bool = False,
) -> Any:
    """Internal graph builder (used for both main graph and subgraphs).

    Args:
        nodes: list of node definitions
        edges: list of edge definitions
        is_subgraph: if True, skip auto-adding START/END nodes
    """
    from app.graph.nodes import build_node

    workflow = StateGraph(dict)

    # Add all nodes
    for node_def in nodes:
        node_id = node_def["id"]
        config = node_def.get("config", {})
        max_retries = config.get("max_retries", 0)
        retry_delay = config.get("retry_delay", 1.0)

        node_fn = build_node(node_def, nodes, max_retries, retry_delay)
        workflow.add_node(node_id, node_fn)

    # Build lookup: node_id -> node_def
    node_defs_by_id = {n["id"]: n for n in nodes}

    # Add edges
    for e in edges:
        from_id = e["from"]
        from_def = node_defs_by_id.get(from_id, {})
        from_type = from_def.get("type", "llm")

        if from_type == "condition":
            # Use conditional_edges: routing function reads __condition_target from state
            def make_routing_fn(route_config: dict) -> Callable[[dict], str]:
                def routing_fn(state: dict) -> str:
                    return state.get("__condition_target", route_config.get("false", ""))

                return routing_fn

            cfg = from_def.get("config", {})
            route_config = cfg.get("routes", {})
            workflow.add_conditional_edges(
                from_id,
                make_routing_fn(route_config),
                route_config,
            )
        else:
            workflow.add_edge(from_id, e["to"])

    if not is_subgraph:
        if nodes:
            workflow.set_entry_point(nodes[0]["id"])
        workflow.set_finish_point("__end__")

    return workflow.compile()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def build_graph(graph_definition: dict[str, Any]) -> Any:
    """Build a LangGraph from JSON nodes/edges definition.

    Args:
        graph_definition: dict with "nodes" and "edges" keys

    Returns:
        A compiled LangGraph

    Raises:
        ValidationError: if JSON structure is invalid
        BuildError: if compilation fails
    """
    nodes = _validate_graph_def(graph_definition)
    edges = graph_definition.get("edges", [])

    try:
        return _build_graph_impl(nodes, edges, is_subgraph=False)
    except ValidationError:
        raise
    except Exception as exc:
        raise BuildError(f"Failed to compile graph: {exc}") from exc
