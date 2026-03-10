from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.websocket.manager import manager
from app.api.deps import get_current_user
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter()

@router.websocket("/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

@router.post("/broadcast/{user_id}")
async def broadcast_to_user(user_id: str, data: dict):
    """Internal endpoint for telemetry simulator to push updates"""
    await manager.broadcast_to_user(user_id, data)
    return {"status": "broadcasted"}
