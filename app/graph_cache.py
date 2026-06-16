"""In-memory cache for compiled LangGraph graphs."""

from typing import Any

# workflow_id -> CompiledGraph
_graph_cache: dict[int, Any] = {}


def cache_graph(workflow_id: int, graph: Any) -> None:
    """Cache a compiled graph by workflow ID."""
    _graph_cache[workflow_id] = graph


def get_cached_graph(workflow_id: int) -> Any | None:
    """Get a cached compiled graph, or None if not found."""
    return _graph_cache.get(workflow_id)


def is_cached(workflow_id: int) -> bool:
    """Check if a workflow graph is cached."""
    return workflow_id in _graph_cache


def clear_cache(workflow_id: int | None = None) -> None:
    """Clear cache for a specific workflow, or all if workflow_id is None."""
    if workflow_id is None:
        _graph_cache.clear()
    else:
        _graph_cache.pop(workflow_id, None)
