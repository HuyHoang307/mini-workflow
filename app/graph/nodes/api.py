"""API node builder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

import httpx

from app.graph.base import resolve_key, retry_loop, write_key
from app.graph.nodes.base import register_node_builder


@register_node_builder("api")
def build_api_node(
    node_def: dict,
    all_node_defs: list[dict],
    max_retries: int = 0,
    retry_delay: float = 1.0,
) -> Callable[[dict], dict]:
    """Build an API node function."""
    from app.nodes.api import APIConfig

    config = node_def.get("config", {})
    cfg = APIConfig(type="api", **config)

    def api_node_fn(state: dict) -> dict:
        def _run():
            import time as time_module

            inputs = {key: resolve_key(state, key) for key in cfg.input_keys}
            url = cfg.url
            for k, v in inputs.items():
                url = url.replace(f"{{{k}}}", str(v))

            start = time_module.perf_counter()
            with httpx.Client(timeout=cfg.timeout) as client:
                response = client.request(cfg.method, url)
            elapsed_ms = (time_module.perf_counter() - start) * 1000

            try:
                body = response.json()
            except Exception:
                body = response.text

            output = {
                "status_code": response.status_code,
                "body": body,
                "headers": dict(response.headers),
                "elapsed_ms": elapsed_ms,
            }
            return write_key(state, cfg.output_key, output)

        return retry_loop(_run, max_retries, retry_delay)

    return api_node_fn
