"""LLM node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from app.nodes.llm import LLMConfig

from app.graph.base import resolve_key, retry_loop, write_key
from app.graph.nodes.base import register_node_builder


@register_node_builder("llm")
def build_llm_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build an LLM node function."""
    from app.nodes.llm import LLMConfig
    from langchain_google_genai import ChatGoogleGenerativeAI

    config = node_def.get("config", {})
    cfg = LLMConfig(type="llm", **config)
    llm = ChatGoogleGenerativeAI(model=cfg.model)

    def llm_node_fn(state: dict) -> dict:
        def _run():
            inputs = {key: resolve_key(state, key) for key in cfg.input_keys}
            prompt = cfg.prompt
            for k, v in inputs.items():
                prompt = prompt.replace(f"{{{k}}}", str(v))
            response = llm.invoke(prompt)
            return write_key(state, cfg.output_key, str(response))

        return retry_loop(_run, max_retries, retry_delay)

    return llm_node_fn
