"""Cursor-based pagination helpers."""

import base64
import json
from typing import Any, Optional

from pydantic import BaseModel


def encode_cursor(value: Any) -> str:
    """Encode a cursor value for pagination."""
    return base64.urlsafe_b64encode(json.dumps({"v": str(value)}).encode()).decode()


def decode_cursor(cursor: str) -> Any:
    """Decode a cursor value."""
    try:
        data = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        return data.get("v")
    except Exception:
        return None


def paginate(
    items: list,
    cursor_field: str = "id",
    limit: int = 50,
) -> tuple[list[Any], Optional[str]]:
    """Apply cursor-based pagination to a list of items."""
    if not items:
        return [], None
    has_more = len(items) > limit
    items = items[:limit]
    next_cursor = None
    if has_more:
        last_item = items[-1]
        cursor_value = getattr(last_item, cursor_field, str(last_item.get(cursor_field, "")))
        next_cursor = encode_cursor(cursor_value)
    return items, next_cursor