import json
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.models.message import Message

router = APIRouter()


@router.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: str,
    token: str = Query(...),
):
    # Verify token
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid token")
        return

    user_id = payload.get("user_id")
    username = payload.get("sub")

    manager = websocket.app.state.manager

    await manager.connect(websocket, room_id, str(user_id), username)

    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)

            if message_data["type"] == "message":
                # Broadcast message
                broadcast_data = {
                    "type": "message",
                    "id": str(datetime.utcnow().timestamp()),
                    "user": username,
                    "user_id": user_id,
                    "content": message_data["content"],
                    "timestamp": datetime.utcnow().isoformat(),
                }
                await manager.publish(room_id, broadcast_data)

            elif message_data["type"] == "typing":
                await manager.publish(room_id, {
                    "type": "typing",
                    "user": username,
                    "is_typing": message_data.get("is_typing", True),
                })

            elif message_data["type"] == "read":
                await manager.publish(room_id, {
                    "type": "read_receipt",
                    "message_id": message_data["message_id"],
                    "read_by": username,
                })

    except WebSocketDisconnect:
        await manager.disconnect(websocket, room_id, str(user_id), username)
    except Exception as e:
        await manager.disconnect(websocket, room_id, str(user_id), username)
