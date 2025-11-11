from typing import Dict
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        print(f"{user_id} connected.")

    def disconnect(self, user_id: str):
        self.active_connections.pop(user_id, None)
        print(f"{user_id} disconnected.")

    async def broadcast(self, sender_id: str, message: dict):
        for uid, ws in self.active_connections.items():
            if uid != sender_id:
                await ws.send_json(message)
