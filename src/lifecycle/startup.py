import asyncio
import time
from src.config import (
    REDIS_BROADCAST_CHANNEL,
    REDIS_CONN_COUNT_KEY,
    SHUTDOWN_TIMEOUT_SECONDS,
    NOTIFICATION_INTERVAL_SECONDS,
    REDIS_PUBSUB_MESSAGE_TYPE 
)

async def redis_subscriber(redis_client, manager, logger):
    pubsub = redis_client.pubsub()
    await pubsub.subscribe(REDIS_BROADCAST_CHANNEL)

    try:
        async for msg in pubsub.listen():
            if msg["type"] == REDIS_PUBSUB_MESSAGE_TYPE:
                await manager.broadcast_local(msg["data"])
    finally:
        await pubsub.unsubscribe(REDIS_BROADCAST_CHANNEL)
        await pubsub.close()


async def periodic_notifications(redis_client, shutdown_event, logger):
    logger.info("Notification task started")

    try:
        while not shutdown_event.is_set():
            try:
                await asyncio.sleep(NOTIFICATION_INTERVAL_SECONDS)
                msg = "Test notification from server"
                logger.info("Publishing to Redis: %s", msg)
                await redis_client.publish(REDIS_BROADCAST_CHANNEL, msg)
            except Exception as exc:
                logger.exception(
                    "Error in notification task; will retry: %s",
                    exc,
                )
                await asyncio.sleep(5) 
    except asyncio.CancelledError:
        logger.info("Notification task cancelled")
        raise
    finally:
        logger.info("Notification task finished")


async def graceful_shutdown(
    redis_client,
    manager,
    logger,
):
    deadline = time.time() + SHUTDOWN_TIMEOUT_SECONDS

    while True:
        total = int(await redis_client.get(REDIS_CONN_COUNT_KEY) or 0)
        if total == 0 or time.time() >= deadline:
            break
        logger.info("Waiting for clients to disconnect. Global: %d", total)
        await asyncio.sleep(5)
