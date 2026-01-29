import asyncio
from typing import Set, Optional
from fastapi import WebSocket
import redis.asyncio as redis
from src.config import REDIS_CONN_COUNT_KEY

class ConnectionManager:
    def __init__(self, logger):
        self._connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()
        self._logger = logger

    @property
    def local_active_connections(self) -> int:
        return len(self._connections)

    async def connect(
        self,
        websocket: WebSocket,
        redis_client: Optional[redis.Redis] = None,
    ):
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

        if redis_client:
            await redis_client.incr(REDIS_CONN_COUNT_KEY)

        self._logger.info(
            "Client connected. Local active connections: %d",
            self.local_active_connections,
        )

    async def disconnect(
        self,
        websocket: WebSocket,
        redis_client: Optional[redis.Redis] = None,
    ):
        async with self._lock:
            self._connections.discard(websocket)

        if redis_client:
            await redis_client.decr(REDIS_CONN_COUNT_KEY)

        self._logger.info(
            "Client disconnected. Local active connections: %d",
            self.local_active_connections,
        )

    async def broadcast_local(self, message: str):
        async with self._lock:
            connections = list(self._connections)

        for ws in connections:
            try:
                if isinstance(message, (bytes, bytearray)):
                    await ws.send_bytes(message)
                else:
                    await ws.send_text(message)
            except Exception as exc:
                self._logger.warning(
                    "Failed to send message; removing connection: %s",
                    exc,
                )
                await self.disconnect(ws)
