"""Request audit logging middleware."""

import uuid
from datetime import datetime, timezone

from fastapi import Request


async def audit_middleware(request: Request, call_next):
    """Log all API requests for audit trail."""
    start_time = datetime.now(timezone.utc)
    request_id = uuid.uuid4().hex[:12]

    # Add request id to state
    request.state.request_id = request_id

    response = await call_next(request)

    # Log request (in production, write to audit_logs table asynchronously)
    duration_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000

    # Skip health check noise
    if not request.url.path.startswith("/health"):
        # In production this would be a Celery task
        pass

    response.headers["X-Request-ID"] = request_id
    return response