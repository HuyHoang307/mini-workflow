"""Agent node definition."""

from typing import Any

from pydantic import BaseModel, Field

from app.nodes.base import NodeConfig, NodeOutput


class AgentConfig(NodeConfig):
    """Config for Agent node.

    Represents a LangGraph Agent with tools and stateful conversation.
    """

    type: str = "agent"
    model: str = Field(description="Model name for the agent")
    system_prompt: str = Field(description="System prompt defining agent behavior")
    tools: list[str] = Field(
        default_factory=list,
        description="List of available tool names for this agent",
    )
    input_keys: list[str] = Field(
        default_factory=list,
        description="State keys to read as input (dot notation)",
    )
    output_key: str = Field(
        default="output",
        description="State key to write the agent's final response into",
    )
    max_iterations: int = Field(
        default=10,
        ge=1,
        description="Max number of agent thinking loops before forced stop",
    )


class AgentOutput(NodeOutput):
    """Output from Agent node."""

    response: str = Field(description="The agent's final text response")
    model: str = Field(description="Model used by the agent")
    tool_calls: list[dict[str, Any]] = Field(
        default_factory=list,
        description="List of tool calls made during agent execution",
    )
    iterations: int = Field(description="Number of agent loops executed")
