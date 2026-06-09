"""Main agent orchestration loop — long-running Celery task entry point."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any


class AgentOrchestrator:
    """Coordinate RAG, web search, LLM generation, and workflow validation."""

    def __init__(
        self,
        *,
        chat_id: str,
        user_id: str,
        message: str,
    ) -> None:
        self.chat_id = chat_id
        self.user_id = user_id
        self.message = message

    async def run(self) -> AsyncIterator[dict[str, Any]]:
        """Execute the agent loop and yield progress events for SSE streaming.

        Yields event dicts with a ``type`` field:
        - ``thinking``: status update text
        - ``workflow_update``: partial or final workflow JSON
        - ``error``: non-fatal or fatal error message
        - ``done``: loop finished successfully
        """

        raise NotImplementedError
        yield  # pragma: no cover

    async def publish_event(self, event: dict[str, Any]) -> None:
        """Publish a progress event to Redis for SSE relay."""

        raise NotImplementedError
