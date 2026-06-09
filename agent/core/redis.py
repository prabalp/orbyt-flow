"""Redis connection helpers for Celery and pub/sub progress streaming."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import redis
import redis.asyncio as aioredis

from core.config import get_settings

if TYPE_CHECKING:
    from redis.asyncio import Redis

logger = logging.getLogger(__name__)

_client: Redis | None = None


async def connect() -> bool:
    """Create the global async Redis client.

    Returns True when connected, False if Redis is unavailable.
    """

    global _client

    if _client is not None:
        return True

    settings = get_settings()

    try:
        _client = aioredis.from_url(settings.redis_url, decode_responses=True)
        await _client.ping()
        logger.info("Connected to Redis")
        return True
    except Exception:
        logger.warning(
            "Redis unavailable at startup; pub/sub features disabled until connected",
            exc_info=True,
        )
        _client = None
        return False


async def disconnect() -> None:
    """Close the global async Redis client."""

    global _client

    if _client is None:
        return

    await _client.aclose()
    _client = None


async def get_redis() -> Redis:
    """Return the active Redis client, connecting lazily if needed."""

    if _client is None:
        connected = await connect()
        if not connected or _client is None:
            raise RuntimeError(
                "Redis is unavailable. Ensure Redis is running and REDIS_URL is configured."
            )

    return _client


def get_sync_redis() -> redis.Redis:
    """Return a synchronous Redis client for Celery task progress publishing."""

    settings = get_settings()
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)
