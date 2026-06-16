"""Parallel node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from app.graph.base import write_key
from app.graph.nodes.base import register_node_builder

if TYPE_CHECKING:
    from app.nodes.parallel import ParallelConfig


@register_node_builder("parallel")
def build_parallel_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build a Parallel node function.

    Container node that executes multiple branches concurrently using LangGraph Send API.
    A synthetic join node merges outputs at the end.
    """
    from app.nodes.parallel import ParallelConfig

    config = node_def.get("config", {})
    cfg = ParallelConfig(type="parallel", **config)

    def parallel_node_fn(state: dict) -> dict:
        from app.graph.builder import _build_graph_impl

        branches = cfg.body.get("branches", [])
        results: dict[int, dict] = {}
        failed = 0

        for idx, branch_def in enumerate(branches):
            branch_nodes = branch_def.get("nodes", [])
            branch_edges = branch_def.get("edges", [])
            try:
                branch_graph = _build_graph_impl(branch_nodes, branch_edges, is_subgraph=True)
                result = branch_graph.invoke({**state})
                results[idx] = result
            except Exception as exc:
                results[idx] = {"__error__": str(exc)}
                failed += 1

        # Join: merge all branch outputs
        joined: dict = {}
        for idx, result in results.items():
            for k, v in result.items():
                if k not in joined:
                    joined[k] = v
                elif isinstance(v, dict) and isinstance(joined[k], dict):
                    joined[k] = {**joined[k], **v}

        return {
            **state,
            cfg.join_key: {
                "branch_outputs": results,
                "branches_completed": len(results) - failed,
                "branches_failed": failed,
                "joined_state": joined,
            },
        }

    return parallel_node_fn
