"""PostgreSQL persistence for chat sessions and generated workflows."""

from __future__ import annotations

import json
import logging
from typing import Any

from core.database import get_pool

logger = logging.getLogger(__name__)

CREATE_CHATS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS chats (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT 'New Chat',
    workflow_json JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""


async def ensure_schema() -> None:
    """Create the chats table if it does not exist."""

    pool = await get_pool()
    async with pool.acquire() as connection:
        await connection.execute(CREATE_CHATS_TABLE_SQL)


async def save_chat_workflow(
    *,
    chat_id: str,
    user_id: str,
    workflow: dict[str, Any],
) -> None:
    """Persist the final workflow JSON for a chat session."""

    await ensure_schema()

    title = workflow.get("name") or "New Chat"
    workflow_json = json.dumps(workflow)

    pool = await get_pool()
    async with pool.acquire() as connection:
        await connection.execute(
            """
            INSERT INTO chats (id, user_id, title, workflow_json, updated_at)
            VALUES ($1, $2, $3, $4::jsonb, NOW())
            ON CONFLICT (id) DO UPDATE SET
                user_id = EXCLUDED.user_id,
                title = EXCLUDED.title,
                workflow_json = EXCLUDED.workflow_json,
                updated_at = NOW()
            """,
            chat_id,
            user_id,
            title,
            workflow_json,
        )

    logger.info("Saved workflow for chat %s", chat_id)
