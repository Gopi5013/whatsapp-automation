from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.ws.manager import manager

router = APIRouter()


@router.websocket("/ws/drivers/{driver_id}")
async def ws_driver(driver_id: int, websocket: WebSocket):
    await manager.connect(driver_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(driver_id, websocket)

