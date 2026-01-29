from fastapi import WebSocket, WebSocketDisconnect
from src.ws.manager import ConnectionManager

def create_ws_router(manager: ConnectionManager, redis_client, logger):

    async def websocket_endpoint(websocket: WebSocket):
        await manager.connect(websocket, redis_client)

        try:
            while True:
                data = await websocket.receive_text()
                logger.info("Received from client: %s", data)
                await websocket.send_text(f"Echo: {data}")

        except WebSocketDisconnect:
            await manager.disconnect(websocket, redis_client)

    return websocket_endpoint
