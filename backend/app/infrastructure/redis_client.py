import redis.asyncio as redis
from app.core.config import settings

# Async Redis client for FastAPI WebSockets
async_redis_client = redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)

import redis as sync_redis
# Sync Redis client for Celery Workers
sync_redis_client = sync_redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
