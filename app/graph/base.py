"""Shared helpers for graph building."""

from __future__ import annotations

from typing import Any


def resolve_key(state: dict, key: str) -> Any:
    """Resolve a dot-notation key from state dict.

    Args:
        state: the graph state dict
        key: dot-notation key like 'node-a.result' or plain key like 'output'

    Returns:
        The value at that key path, or None if not found
    """
    if "." not in key:
        return state.get(key)
    parts = key.split(".")
    val = state
    for part in parts:
        if isinstance(val, dict):
            val = val.get(part)
        else:
            return None
    return val


def write_key(state: dict, key: str, value: Any) -> dict:
    """Write a value into state using dot notation.

    Args:
        state: the graph state dict
        key: dot-notation key like 'node-a.result'
        value: value to write

    Returns:
        New state dict with the value written
    """
    if "." not in key:
        return {**state, key: value}
    parts = key.split(".")
    result = {**state}
    current = result
    for part in parts[:-1]:
        if part not in current:
            current[part] = {}
        current = current[part]
    current[parts[-1]] = value
    return result


def retry_loop(fn: callable, max_retries: int = 0, retry_delay: float = 1.0) -> Any:
    """Execute a function with retry logic.

    Args:
        fn: callable to execute
        max_retries: max retry attempts
        retry_delay: delay between retries in seconds

    Returns:
        Result of fn()

    Raises:
        Last exception if all retries exhausted
    """
    import time

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            return fn()
        except Exception as exc:
            last_error = exc
            if attempt < max_retries:
                time.sleep(retry_delay)
            else:
                raise
    raise last_error
