"""
Context management module.
Provides request context for tracking execution information.
"""

import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Dict, Optional, Any

# Context variable for storing the current request context
_request_context: ContextVar[Optional["Context"]] = ContextVar(
    "request_context", default=None
)


@dataclass
class Context:
    """
    Request context for tracking execution information.

    Attributes:
        run_id: Unique identifier for this execution run
        logid: Log identifier for tracing
        method: Method or operation being executed
        project_id: Project identifier
        space_id: Space identifier (for multi-tenant deployments)
        headers: HTTP headers associated with the request
        x_tt_env: Environment flag (e.g., "DEV", "PROD")
    """

    run_id: str
    logid: str
    method: str
    project_id: str = ""
    space_id: str = ""
    headers: Dict[str, str] = field(default_factory=dict)
    x_tt_env: str = ""

    @classmethod
    def from_headers(cls, method: str, headers: Any) -> "Context":
        """Create a Context from HTTP headers."""
        run_id = str(uuid.uuid4())
        logid = run_id  # Use same ID for simplicity

        # Extract headers if available
        header_dict = {}
        if headers:
            if hasattr(headers, "items"):
                header_dict = dict(headers.items())
            elif isinstance(headers, dict):
                header_dict = headers.copy()

        return cls(
            run_id=run_id,
            logid=logid,
            method=method,
            headers=header_dict,
            project_id=_get_header_value(header_dict, "x-project-id", ""),
            space_id=_get_header_value(header_dict, "x-space-id", ""),
            x_tt_env=_get_header_value(header_dict, "x-tt-env", ""),
        )


def _get_header_value(headers: Dict[str, str], key: str, default: str = "") -> str:
    """Get a header value, trying both lowercase and original case."""
    if key in headers:
        return headers[key]
    # Try case-insensitive lookup
    for k, v in headers.items():
        if k.lower() == key.lower():
            return v
    return default


def new_context(method: str, headers: Any = None) -> Context:
    """
    Create a new Context instance.

    Args:
        method: The method or operation name
        headers: HTTP headers (can be dict, Headers object, or None)

    Returns:
        A new Context instance
    """
    return Context.from_headers(method, headers)


def get_current_context() -> Optional[Context]:
    """
    Get the current context from the context variable.

    Returns:
        The current Context or None if not set
    """
    return _request_context.get()


def set_context(ctx: Context) -> None:
    """
    Set the current context in the context variable.

    Args:
        ctx: The Context to set as current
    """
    _request_context.set(ctx)


def default_headers(ctx: Optional[Context] = None) -> Dict[str, str]:
    """
    Get default HTTP headers for LLM API calls.

    Args:
        ctx: Optional Context to extract headers from

    Returns:
        Dictionary of default headers
    """
    headers = {}

    if ctx:
        # Add tracing headers from context
        if ctx.logid:
            headers["x-tt-logid"] = ctx.logid
        if ctx.run_id:
            headers["x-run-id"] = ctx.run_id
        if ctx.project_id:
            headers["x-project-id"] = ctx.project_id
        if ctx.space_id:
            headers["x-space-id"] = ctx.space_id

        # Include any headers from the original request
        if ctx.headers:
            for key, value in ctx.headers.items():
                # Only include non-standard headers for LLM calls
                if key.lower().startswith("x-"):
                    headers[key] = value

    return headers


__all__ = [
    "Context",
    "new_context",
    "get_current_context",
    "set_context",
    "default_headers",
    "_request_context",
]
