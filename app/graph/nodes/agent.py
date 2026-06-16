"""Agent node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from app.nodes.agent import AgentConfig

from app.graph.base import resolve_key, retry_loop, write_key
from app.graph.nodes.base import register_node_builder


@register_node_builder("agent")
def build_agent_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build an Agent node function."""
    from app.nodes.agent import AgentConfig
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langgraph.prebuilt import create_react_agent

    config = node_def.get("config", {})
    cfg = AgentConfig(type="agent", **config)
    llm = ChatGoogleGenerativeAI(model=cfg.model)
    tools = []  # TODO: wire tools registry

    def agent_node_fn(state: dict) -> dict:
        def _run():
            inputs = {key: resolve_key(state, key) for key in cfg.input_keys}
            agent = create_react_agent(llm, tools=tools)
            result = agent.invoke(
                {
                    "messages": [
                        ("system", cfg.system_prompt),
                        ("user", str(inputs)),
                    ]
                }
            )
            final_msg = result["messages"][-1]
            return write_key(state, cfg.output_key, final_msg.content)

        return retry_loop(_run, max_retries, retry_delay)

    return agent_node_fn
