from fastapi import FastAPI
from src.logging import setup_logging
from src.redisio import create_redis_client
from src.ws.manager import ConnectionManager
from src.ws.routes import create_ws_router
from src.lifecycle.startup import (
    redis_subscriber,
    periodic_notifications,
    graceful_shutdown,
)
import asyncio

logger = setup_logging()
app = FastAPI()
shutdown_event = asyncio.Event()

@app.on_event("startup")
async def startup():
    app.state.redis = await create_redis_client()
    app.state.manager = ConnectionManager(logger)

    app.add_api_websocket_route(
        "/ws",
        create_ws_router(
            app.state.manager,
            app.state.redis,
            logger,
        ),
    )

    app.state.subscriber_task = asyncio.create_task(
        redis_subscriber(app.state.redis, app.state.manager, logger)
    )
    app.state.notification_task = asyncio.create_task(
        periodic_notifications(app.state.redis, shutdown_event, logger)
    )

@app.on_event("shutdown")
async def shutdown():
    shutdown_event.set()

    for task in (
        app.state.notification_task,
        app.state.subscriber_task,
    ):
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    await graceful_shutdown(
        app.state.redis,
        app.state.manager,
        logger,
    )
