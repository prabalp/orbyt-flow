"""Celery worker and task definitions for the agent service."""

from __future__ import annotations

from celery import Celery

from core.config import get_settings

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

    return f"agent:progress:{chat_id}"


@celery_app.task(name="agent.run_agent_loop", bind=True)
def run_agent_loop(
    self,
    *,
    chat_id: str,
    user_id: str,
    message: str,
) -> dict:
    """Celery task that runs the agent orchestrator loop for a chat message.

    Progress events are published to Redis on ``agent:progress:{chat_id}``
    for the SSE endpoint to relay to the client.
    """

    raise NotImplementedError
