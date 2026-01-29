import redis.asyncio as redis
from src.config import REDIS_URL

async def create_redis_client() -> redis.Redis:
    return redis.from_url(REDIS_URL, decode_responses=True)