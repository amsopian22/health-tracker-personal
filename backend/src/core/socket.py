"""
WebSocket Manager for handling real-time connections.
"""
from typing import Dict

from fastapi import WebSocket


class ConnectionManager:
    """
    Manages active WebSocket connections.
    """
    def __init__(self):
        # Map device_id to list of active websockets
        # Allowing multiple clients (e.g., mobile + desktop) for same device
        self.active_connections: Dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, device_id: str):
        await websocket.accept()
        if device_id not in self.active_connections:
            self.active_connections[device_id] = []
        self.active_connections[device_id].append(websocket)

    def disconnect(self, websocket: WebSocket, device_id: str):
        if device_id in self.active_connections:
            if websocket in self.active_connections[device_id]:
                self.active_connections[device_id].remove(websocket)
            if not self.active_connections[device_id]:
                del self.active_connections[device_id]

    async def broadcast(self, message: dict, device_id: str):
        """
        Broadcast message to all clients listening to a specific device.
        """
        if device_id in self.active_connections:
            for connection in self.active_connections[device_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    # Handle disconnected clients gracefully if disconnect() wasn't called
                    pass


manager = ConnectionManager()
