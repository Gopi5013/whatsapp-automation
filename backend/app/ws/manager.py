import asyncio
from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._by_driver_id: dict[int, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, driver_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._by_driver_id[driver_id].add(websocket)

    async def disconnect(self, driver_id: int, websocket: WebSocket) -> None:
        async with self._lock:
            self._by_driver_id[driver_id].discard(websocket)
            if not self._by_driver_id[driver_id]:
                self._by_driver_id.pop(driver_id, None)

    async def send_to_driver(self, driver_id: int, payload: dict) -> None:
        async with self._lock:
            sockets = list(self._by_driver_id.get(driver_id, set()))
        for ws in sockets:
            try:
                await ws.send_json(payload)
            except Exception:
                pass


manager = ConnectionManager()

