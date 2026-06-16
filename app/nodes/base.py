"""Base node schemas."""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Classification of node types.

    Work nodes: perform computation (llm, agent, api)
    Flow nodes: control execution flow (condition, loop, parallel)
    """

    LLM = "llm"
    AGENT = "agent"
    API = "api"
    CONDITION = "condition"
    LOOP = "loop"
    PARALLEL = "parallel"


class NodeConfig(BaseModel):
    """Base config for all nodes."""

    type: NodeType
    max_retries: int = Field(default=0, ge=0, description="Max retry attempts on failure")
    retry_delay: float = Field(default=1.0, ge=0, description="Delay between retries in seconds")


class NodeOutput(BaseModel):
    """Base output for all nodes."""

    success: bool = Field(description="Whether the node executed successfully")
    error: str | None = Field(default=None, description="Error message if success is False")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional execution metadata")
