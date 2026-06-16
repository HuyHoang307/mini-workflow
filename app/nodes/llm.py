"""LLM node definition."""

from typing import Any

from pydantic import BaseModel, Field

from app.nodes.base import NodeConfig, NodeOutput


class LLMConfig(NodeConfig):
    """Config for LLM node.

    Represents a direct LLM call without agent tooling.
    """

    type: str = "llm"
    model: str = Field(description="Model name (e.g., gpt-4o, claude-3-5-sonnet)")
    prompt: str = Field(description="Prompt template for the LLM")
    input_keys: list[str] = Field(
        default_factory=list,
        description="State keys to read as input (dot notation, e.g., 'node-a.result')",
    )
    output_key: str = Field(
        default="output",
        description="State key to write the LLM response into",
    )
    temperature: float = Field(default=0.7, ge=0, le=2, description="Sampling temperature")
    max_tokens: int | None = Field(default=None, description="Max tokens in response")


class LLMOutput(NodeOutput):
    """Output from LLM node."""

    response: str = Field(description="The LLM's text response")
    model: str = Field(description="Model that generated the response")
    usage: dict[str, Any] = Field(
        default_factory=dict,
        description="Token usage statistics {prompt_tokens, completion_tokens, total_tokens}",
    )
