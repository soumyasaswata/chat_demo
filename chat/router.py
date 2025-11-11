from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from chat.connection_manager import ConnectionManager
from chat.services.fanout_service import FanoutService

router = APIRouter()
manager = ConnectionManager()
fanout = FanoutService(manager)

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            message = {"from": user_id, "content": data.get("content")}
            await fanout.fanout_message(user_id, message)
    except WebSocketDisconnect:
        manager.disconnect(user_id)
