import json
from typing import List, Dict, Any
from fastapi import WebSocket
from ..models import WebSocketEventType, WebSocketMessage


class WebSocketManager:
    """
    Manages active WebSocket connections and broadcasts real-time pipeline events
    to downstream services and web dashboards.
    """

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.recent_events: List[Dict[str, Any]] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        # Send initial connection confirmation + recent events
        init_msg = WebSocketMessage(
            event=WebSocketEventType.CONNECTED,
            data={
                "message": "Connected to Finosauras Real-time Concall Stream",
                "active_subscribers": len(self.active_connections),
                "recent_events": self.recent_events[-10:],
            },
        )
        await websocket.send_text(init_msg.model_dump_json())

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, event_type: WebSocketEventType, data: Dict[str, Any]):
        """Broadcasts an event message to all connected subscribers."""
        msg = WebSocketMessage(event=event_type, data=data)
        raw_json = msg.model_dump_json()

        # Cache event
        self.recent_events.append({"event": event_type.value, "timestamp": msg.timestamp, "data": data})
        if len(self.recent_events) > 50:
            self.recent_events.pop(0)

        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_text(raw_json)
            except Exception:
                dead_connections.append(connection)

        for dead in dead_connections:
            self.disconnect(dead)


# Global singleton manager
ws_manager = WebSocketManager()
