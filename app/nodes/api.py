"""API node definition."""

from typing import Any

from pydantic import Field

from app.nodes.base import NodeConfig, NodeOutput


class APIConfig(NodeConfig):
    """Config for API node.

    Work node that makes HTTP requests to external APIs.
    Simple version: no auth or custom headers.
    """

    type: str = "api"
    url: str = Field(description="Full URL to call")
    method: str = Field(
        default="GET",
        description="HTTP method (GET, POST, PUT, DELETE, PATCH)",
    )
    input_keys: list[str] = Field(
        default_factory=list,
        description="State keys to read as input (dot notation)",
    )
    output_key: str = Field(
        default="output",
        description="State key to write the API response into",
    )
    timeout: float = Field(
        default=30.0,
        ge=0,
        description="Request timeout in seconds",
    )


class APIOutput(NodeOutput):
    """Output from API node."""

    status_code: int = Field(description="HTTP status code of the response")
    body: Any = Field(description="Parsed response body (JSON or text)")
    headers: dict[str, str] = Field(
        default_factory=dict,
        description="Response headers",
    )
    elapsed_ms: float = Field(description="Request duration in milliseconds")
