"""WebSocket event handler for real-time updates."""

import json
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections for real-time event streaming."""

    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_to_user(self, user_id: str, event: str, data: dict[str, Any]):
        if user_id in self.active_connections:
            message = json.dumps({"event": event, "data": data})
            for conn in self.active_connections[user_id]:
                try:
                    await conn.send_text(message)
                except Exception:
                    pass

    async def broadcast(self, event: str, data: dict[str, Any]):
        message = json.dumps({"event": event, "data": data})
        for connections in self.active_connections.values():
            for conn in connections:
                try:
                    await conn.send_text(message)
                except Exception:
                    pass


manager = ConnectionManager()


@router.websocket("/ws/events")
async def websocket_events(websocket: WebSocket):
    """WebSocket endpoint for real-time expense and approval events."""
    user_id = "anonymous"
    try:
        # Accept and register
        await websocket.accept()
        # Wait for authentication message
        data = await websocket.receive_json()
        user_id = data.get("user_id", "anonymous")
        await manager.connect(websocket, user_id)

        # Send confirmation
        await websocket.send_json({"event": "connected", "data": {"user_id": user_id}})

        # Keep connection alive and handle incoming messages
        while True:
            try:
                data = await websocket.receive_json()
                # Handle ping/pong
                if data.get("event") == "ping":
                    await websocket.send_json({"event": "pong"})
            except Exception:
                break
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(websocket, user_id)