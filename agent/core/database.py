"""Async PostgreSQL connection management via asyncpg."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import asyncpg

from core.config import get_settings

if TYPE_CHECKING:
    from asyncpg import Pool

logger = logging.getLogger(__name__)

_pool: Pool | None = None


async def connect() -> bool:
    """Create the global asyncpg connection pool.

    Returns True when connected, False if PostgreSQL is unavailable.
    """

    global _pool

    if _pool is not None:
        return True

    settings = get_settings()

    try:
        _pool = await asyncpg.create_pool(dsn=settings.database_url)
        logger.info("Connected to PostgreSQL")
        return True
    except Exception:
        logger.warning(
            "PostgreSQL unavailable at startup; database features disabled until connected",
            exc_info=True,
        )
        return False


async def disconnect() -> None:
    """Close the global asyncpg connection pool."""

    global _pool

    if _pool is None:
        return

    await _pool.close()
    _pool = None


async def get_pool() -> Pool:
    """Return the active connection pool, connecting lazily if needed."""

    if _pool is None:
        connected = await connect()
        if not connected or _pool is None:
            raise RuntimeError(
                "Database is unavailable. Ensure PostgreSQL is running and "
                "DATABASE_URL is configured."
            )

    return _pool
