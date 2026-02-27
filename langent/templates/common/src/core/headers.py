"""
Header utilities for API requests.
Provides functions to build HTTP headers for various API calls.
"""

from typing import Any, Dict, Optional

from .context import Context


def build_headers(
    ctx: Optional[Context] = None,
    additional_headers: Optional[Dict[str, str]] = None,
    include_tracing: bool = True,
) -> Dict[str, str]:
    """
    Build HTTP headers for API requests.

    Args:
        ctx: Optional Context for tracing information
        additional_headers: Additional headers to include
        include_tracing: Whether to include tracing headers

    Returns:
        Dictionary of HTTP headers
    """
    headers: Dict[str, str] = {}

    # Add tracing headers from context
    if include_tracing and ctx:
        if ctx.logid:
            headers["x-tt-logid"] = ctx.logid
        if ctx.run_id:
            headers["x-run-id"] = ctx.run_id
        if ctx.project_id:
            headers["x-project-id"] = ctx.project_id
        if ctx.space_id:
            headers["x-space-id"] = ctx.space_id
        if ctx.x_tt_env:
            headers["x-tt-env"] = ctx.x_tt_env

        # Include forwarded headers from original request
        if ctx.headers:
            for key, value in ctx.headers.items():
                # Only include x- headers for tracing
                if key.lower().startswith("x-") and key.lower() not in headers:
                    headers[key] = value

    # Add additional headers
    if additional_headers:
        headers.update(additional_headers)

    # Set default content type if not present
    if "content-type" not in headers:
        headers["content-type"] = "application/json"

    return headers


def get_auth_header(api_key: str, auth_type: str = "Bearer") -> Dict[str, str]:
    """
    Get authentication header.

    Args:
        api_key: API key for authentication
        auth_type: Type of authentication (Bearer, Basic, etc.)

    Returns:
        Dictionary with authorization header
    """
    return {"authorization": f"{auth_type} {api_key}"}


__all__ = ["build_headers", "get_auth_header"]
