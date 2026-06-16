"""Condition node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from app.graph.base import resolve_key, write_key
from app.graph.nodes.base import register_node_builder


@register_node_builder("condition")
def build_condition_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build a Condition node function.

    Flow node that evaluates a condition and writes routing target to state.
    The graph builder reads __condition_target to perform conditional_edges routing.
    """
    from app.nodes.condition import ConditionConfig

    config = node_def.get("config", {})
    cfg = ConditionConfig(type="condition", **config)

    def condition_node_fn(state: dict) -> dict:
        inputs = {key: resolve_key(state, key) for key in cfg.input_keys}

        if cfg.expression:
            result = bool(eval(cfg.expression, {"state": state, **inputs}))
        else:
            from langchain_google_genai import ChatGoogleGenerativeAI

            llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
            prompt = (
                f"Given the following context, determine if the condition is true or false.\n"
                f"Context: {inputs}\nReturn only 'true' or 'false'."
            )
            response = llm.invoke(prompt)
            result = "true" in response.content.lower()

        route = "true" if result else "false"
        target = cfg.routes.get(route, cfg.routes.get("false"))

        new_state = {
            **state,
            "__condition_result": result,
            "__condition_route": route,
        }
        return write_key(new_state, "__condition_target", target)

    return condition_node_fn
