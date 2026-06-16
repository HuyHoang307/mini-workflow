"""Loop node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from app.graph.base import write_key
from app.graph.nodes.base import register_node_builder

if TYPE_CHECKING:
    from app.nodes.loop import LoopConfig


@register_node_builder("loop")
def build_loop_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build a Loop node function.

    Container node that executes a sub-graph repeatedly until condition is false
    or max_iterations is reached.
    """
    from app.nodes.loop import LoopConfig

    config = node_def.get("config", {})
    cfg = LoopConfig(type="loop", **config)

    def loop_node_fn(state: dict) -> dict:
        from app.graph.builder import _build_graph_impl

        body_def = cfg.body.model_dump()
        body_nodes = body_def.get("nodes", [])
        body_edges = body_def.get("edges", [])

        if not body_nodes:
            return write_key(state, cfg.iteration_key, 0)

        iterations = 0
        current_state = {**state}

        while iterations < cfg.max_iterations:
            try:
                body_graph = _build_graph_impl(body_nodes, body_edges, is_subgraph=True)
                current_state = body_graph.invoke(current_state)
            except Exception as exc:
                errors = current_state.get("__errors__", [])
                errors.append(
                    {
                        "node_id": node_def["id"],
                        "error": str(exc),
                        "iteration": iterations,
                    }
                )
                current_state = write_key(current_state, "__errors__", errors)
                break

            guard_result = current_state.get("__condition_result")
            if guard_result is None:
                break
            if guard_result is False:
                return {
                    **state,
                    cfg.iteration_key: iterations,
                    f"{node_def['id']}.output": {
                        "iterations_completed": iterations,
                        "final_state": current_state,
                        "exited_via": "false",
                    },
                }

            iterations += 1

        if iterations >= cfg.max_iterations:
            errors = current_state.get("__errors__", [])
            errors.append(
                {
                    "node_id": node_def["id"],
                    "error": "max_iterations reached",
                    "iterations": iterations,
                }
            )
            current_state = write_key(current_state, "__errors__", errors)

        return {
            **state,
            cfg.iteration_key: iterations,
            f"{node_def['id']}.output": {
                "iterations_completed": iterations,
                "final_state": current_state,
                "exited_via": "max_iterations",
            },
        }

    return loop_node_fn
