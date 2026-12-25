"""Shared FastAPI dependencies."""

from __future__ import annotations

from uuid import uuid4

from fastapi import Request

from app.agent.memory import SessionMemory
from app.config import Settings, get_settings
from app.guardrails.rate_limit import RateLimiter


def get_config() -> Settings:
    """Return the cached settings."""
    return get_settings()


def get_session_id(request: Request) -> str:
    """Return the session id, creating one if needed."""
    session = request.session
    sid = session.get("sid")
    if not sid:
        sid = uuid4().hex
        session["sid"] = sid
    return sid


_memory = SessionMemory()
_rate_limiter: RateLimiter | None = None


def get_memory() -> SessionMemory:
    """Return the in-memory session store."""
    return _memory


def get_rate_limiter() -> RateLimiter:
    """Return the process-wide rate limiter."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter(max_per_minute=get_settings().rate_limit_per_minute)
    return _rate_limiter
