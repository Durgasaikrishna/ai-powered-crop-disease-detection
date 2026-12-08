"""FastAPI authentication dependencies for protecting private endpoints."""

from __future__ import annotations

from typing import Any, Dict

from fastapi import Header, HTTPException, Request

from .services.auth_service import get_user_by_token


def extract_bearer_token(authorization: str | None) -> str:
    """Parse an Authorization: Bearer <token> header value."""
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "AUTH_REQUIRED",
                "message": "Authentication required. Please log in to continue.",
            },
        )
    parts = authorization.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise HTTPException(
            status_code=401,
            detail={
                "code": "INVALID_AUTH_HEADER",
                "message": "Invalid authorization token format.",
            },
        )
    return parts[1].strip()


def get_current_user(
    request: Request,
    authorization: str | None = Header(default=None),
) -> Dict[str, Any]:
    """Validate Bearer token against SQLite sessions and return the current user."""
    token = extract_bearer_token(authorization)
    settings = request.app.state.settings
    user = get_user_by_token(settings.db_path, token)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "SESSION_EXPIRED",
                "message": "Your session has expired or is invalid. Please log in again.",
            },
        )
    return user
