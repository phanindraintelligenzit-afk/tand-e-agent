"""Event publishing helpers for Redis Pub/Sub."""

import json
import uuid
from datetime import datetime, timezone
from typing import Any

import redis.asyncio as aioredis

from app.config import settings


async def publish_event(
    event_type: str,
    data: dict[str, Any],
    company_id: str = "",
    actor_id: str = "",
    correlation_id: str | None = None,
) -> None:
    """Publish an event to the Redis Pub/Sub event bus."""
    event = {
        "event_id": f"evt_{uuid.uuid4().hex[:12]}",
        "event_type": event_type,
        "event_version": 1,
        "source": "expense_service",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "company_id": company_id,
        "actor_id": actor_id,
        "correlation_id": correlation_id or uuid.uuid4().hex,
        "data": data,
        "metadata": {
            "idempotency_key": f"idem_{uuid.uuid4().hex[:8]}",
        },
    }
    try:
        r = aioredis.from_url(settings.REDIS_URL)
        await r.publish("events", json.dumps(event))
        await r.aclose()
    except Exception:
        pass  # Fail silently in dev; log in production