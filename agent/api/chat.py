"""Chat API — SSE streaming endpoint for agent interactions."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field
from starlette.responses import StreamingResponse

from core.redis import get_redis
from worker import progress_channel, run_agent_loop

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    """Incoming chat message that triggers the agent loop."""

    message: str = Field(..., min_length=1)
    chat_id: str = Field(..., min_length=1)
    user_id: str = Field(..., min_length=1)


def format_sse(event: dict[str, Any]) -> str:
    """Serialize an event dict as a Server-Sent Events data frame."""

    return f"data: {json.dumps(event)}\n\n"


async def relay_progress_stream(chat_id: str) -> AsyncIterator[str]:
    """Subscribe to Redis pub/sub and relay agent progress as SSE frames.

    Falls back to scaffold events until the orchestrator publishes real progress.
    """

    redis = await get_redis()
    pubsub = redis.pubsub()
    channel = progress_channel(chat_id)

    await pubsub.subscribe(channel)

    try:
        async for message in pubsub.listen():
            if message["type"] != "message":
                continue

            data = message["data"]
            if isinstance(data, bytes):
                data = data.decode("utf-8")

            yield format_sse(json.loads(data))

            event = json.loads(data)
            if event.get("type") == "done":
                break
    except asyncio.CancelledError:
        raise
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()


async def scaffold_progress_stream() -> AsyncIterator[str]:
    """Yield placeholder SSE events demonstrating the expected stream format.

    Used until the Celery worker publishes real progress via Redis.
    """

    events: list[dict[str, Any]] = [
        {"type": "thinking", "text": "Searching knowledge base..."},
        {"type": "thinking", "text": "Generating workflow..."},
        {
            "type": "workflow_update",
            "workflow": {
                "name": "Scaffold Workflow",
                "nodes": [
                    {"id": "step_one", "type": "http_request", "config": {}},
                    {"id": "step_two", "type": "llm_call", "config": {}},
                ],
                "connections": [{"from": "step_one", "to": "step_two"}],
            },
        },
        {"type": "done"},
    ]

    for event in events:
        yield format_sse(event)
        await asyncio.sleep(0.1)


@router.post("/api/chat")
async def chat(request: ChatRequest) -> StreamingResponse:
    """Start the agent loop and stream progress events via SSE."""

    run_agent_loop.delay(
        chat_id=request.chat_id,
        user_id=request.user_id,
        message=request.message,
    )

    # TODO: replace scaffold_progress_stream with relay_progress_stream once
    # the Celery worker publishes events to Redis.
    return StreamingResponse(
        scaffold_progress_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
