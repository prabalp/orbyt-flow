"""Celery worker and task definitions for the agent service."""

from __future__ import annotations

import asyncio
import logging

from celery import Celery

from core.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

celery_app = Celery(
    "orbyt_agent",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)


def progress_channel(chat_id: str) -> str:
    """Return the Redis pub/sub channel name for a chat's agent progress."""

    return f"chat:{chat_id}"


async def _execute_agent_loop(*, chat_id: str, user_id: str, message: str) -> None:
    from agent.orchestrator import AgentOrchestrator

    orchestrator = AgentOrchestrator(
        chat_id=chat_id,
        user_id=user_id,
        message=message,
    )

    async for _event in orchestrator.run():
        pass


@celery_app.task(name="agent.run_agent_loop", bind=True)
def run_agent_loop(
    self,
    *,
    chat_id: str,
    user_id: str,
    message: str,
) -> dict:
    """Celery task that runs the agent orchestrator loop for a chat message.

    Progress events are published to Redis on ``chat:{chat_id}`` for the SSE
    endpoint to relay to the client.
    """

    logger.info("Starting agent loop for chat %s", chat_id)

    try:
        asyncio.run(
            _execute_agent_loop(
                chat_id=chat_id,
                user_id=user_id,
                message=message,
            )
        )
    except Exception:
        logger.exception("Agent loop task failed for chat %s", chat_id)
        raise

    return {"status": "completed", "chat_id": chat_id}


# Alias for `celery -A worker worker`
app = celery_app
