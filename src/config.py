import os
from dotenv import load_dotenv

load_dotenv()

def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} is not set")
    return value

REDIS_URL = require_env("REDIS_URL")
REDIS_BROADCAST_CHANNEL = require_env("REDIS_BROADCAST_CHANNEL")
REDIS_CONN_COUNT_KEY = require_env("REDIS_CONN_COUNT_KEY")

SHUTDOWN_TIMEOUT_SECONDS = 30 * 60

NOTIFICATION_INTERVAL_SECONDS = 10

REDIS_PUBSUB_MESSAGE_TYPE = "message"

