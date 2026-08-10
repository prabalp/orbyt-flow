"""Main agent orchestration loop — long-running Celery task entry point."""

from __future__ import annotations

import json
import logging
from collections.abc import AsyncIterator
from typing import Any

from agent.constants import MAX_VALIDATION_ATTEMPTS, RAG_RELEVANCE_THRESHOLD
from agent import llm, rag, validator, web_search
from core.chats import save_chat_workflow
from core.redis import get_sync_redis

logger = logging.getLogger(__name__)


def progress_channel(chat_id: str) -> str:
    """Return the Redis pub/sub channel for a chat session."""

    return f"chat:{chat_id}"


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

    async def publish_event(self, event: dict[str, Any]) -> None:
        """Publish a progress event to Redis for SSE relay."""

        redis = get_sync_redis()
        redis.publish(progress_channel(self.chat_id), json.dumps(event))

    async def run(self) -> AsyncIterator[dict[str, Any]]:
        """Execute the agent loop and yield progress events for SSE streaming."""

        try:
            async for event in self._run_steps():
                yield event
        except Exception as exc:
            logger.exception("Agent orchestrator failed for chat %s", self.chat_id)
            event = {
                "type": "error",
                "text": f"Agent failed: {exc}",
            }
            await self.publish_event(event)
            yield event

    async def _run_steps(self) -> AsyncIterator[dict[str, Any]]:
        context = await self._step_rag_search()
        workflow = await self._step_generate_workflow(context)
        workflow = await self._step_validate_workflow(workflow)
        if workflow is None:
            return

        credentials = await self._step_detect_credentials(workflow)
        async for event in self._step_finalize(workflow, credentials):
            yield event

    async def _step_rag_search(self) -> str:
        rag_results = await rag.search_workflows(self.message)
        relevant = [
            result for result in rag_results if result.get("score", 0) >= RAG_RELEVANCE_THRESHOLD
        ]

        context_parts: list[str] = []

        if relevant:
            for index, result in enumerate(relevant, start=1):
                summary = result.get("summary") or f"Example {index}"
                workflow = result.get("workflow", {})
                context_parts.append(
                    f"Example {index} (score={result.get('score', 0):.2f}, {summary}):\n"
                    f"{json.dumps(workflow, indent=2)}"
                )
            event = {
                "type": "thinking",
                "text": f"Found {len(relevant)} relevant examples...",
            }
        else:
            web_results = await web_search.search(self.message)
            for index, result in enumerate(web_results, start=1):
                context_parts.append(
                    f"Web result {index}: {result.get('title', '')}\n{result.get('content', '')}"
                )
            event = {
                "type": "thinking",
                "text": (
                    f"Found {len(web_results)} web references..."
                    if web_results
                    else "No close workflow examples found; using general knowledge..."
                ),
            }

        await self.publish_event(event)
        return "\n\n".join(context_parts)

    async def _step_generate_workflow(self, context: str) -> dict[str, Any]:
        event = {
            "type": "thinking",
            "text": "Generating workflow structure...",
        }
        await self.publish_event(event)

        return await llm.generate_workflow(self.message, context)

    async def _step_validate_workflow(
        self,
        workflow: dict[str, Any],
    ) -> dict[str, Any] | None:
        current = workflow

        for attempt in range(1, MAX_VALIDATION_ATTEMPTS + 1):
            event = {
                "type": "thinking",
                "text": f"Validating... attempt {attempt}",
            }
            await self.publish_event(event)

            result = validator.validate(current)
            if result.valid:
                return current

            if attempt == MAX_VALIDATION_ATTEMPTS:
                error_event = {
                    "type": "error",
                    "text": "Workflow validation failed after 5 attempts.",
                    "errors": result.errors,
                }
                await self.publish_event(error_event)
                return None

            current = await llm.fix_workflow(current, result.errors, self.message)

        return None

    async def _step_detect_credentials(
        self,
        workflow: dict[str, Any],
    ) -> list[dict[str, str]]:
        credentials = await llm.detect_required_credentials(workflow)
        event = {
            "type": "credentials_needed",
            "credentials": credentials,
        }
        await self.publish_event(event)
        return credentials

    async def _step_finalize(
        self,
        workflow: dict[str, Any],
        credentials: list[dict[str, str]],
    ) -> AsyncIterator[dict[str, Any]]:
        try:
            await save_chat_workflow(
                chat_id=self.chat_id,
                user_id=self.user_id,
                workflow=workflow,
            )
        except Exception:
            logger.warning(
                "Unable to persist workflow for chat %s",
                self.chat_id,
                exc_info=True,
            )

        workflow_event = {
            "type": "workflow_update",
            "workflow": workflow,
        }
        await self.publish_event(workflow_event)
        yield workflow_event

        done_event = {"type": "done"}
        await self.publish_event(done_event)
        yield done_event

        logger.info(
            "Completed agent loop for chat %s with %d credential requirements",
            self.chat_id,
            len(credentials),
        )
