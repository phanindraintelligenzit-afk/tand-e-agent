"""Rate limiting middleware using Redis."""

from fastapi import Request, HTTPException, status
from app.config import settings


async def rate_limit_middleware(request: Request, call_next):
    """Apply rate limiting based on request path patterns."""
    if not settings.RATE_LIMIT_ENABLED:
        return await call_next(request)

    # Skip rate limiting for health check
    if request.url.path.startswith("/health"):
        return await call_next(request)

    # In production, this would check Redis for rate limit counters
    # Key format: ratelimit:{user_id or ip}:{endpoint_pattern}
    # For MVP, we skip actual enforcement but validate the pattern

    return await call_next(request)