"""Node type definitions for the workflow engine."""

from app.nodes.agent import AgentConfig, AgentOutput
from app.nodes.api import APIConfig, APIOutput
from app.nodes.base import NodeConfig, NodeOutput, NodeType
from app.nodes.condition import ConditionConfig, ConditionOutput
from app.nodes.llm import LLMConfig, LLMOutput
from app.nodes.loop import LoopConfig, LoopOutput
from app.nodes.parallel import ParallelBranch, ParallelConfig, ParallelOutput

__all__ = [
    "NodeType",
    "NodeConfig",
    "NodeOutput",
    "LLMConfig",
    "LLMOutput",
    "AgentConfig",
    "AgentOutput",
    "APIConfig",
    "APIOutput",
    "ConditionConfig",
    "ConditionOutput",
    "LoopConfig",
    "LoopOutput",
    "ParallelConfig",
    "ParallelOutput",
    "ParallelBranch",
]
