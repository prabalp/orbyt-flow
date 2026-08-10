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
    """Subscribe to Redis pub/sub and relay agent progress as SSE frames."""

    redis = await get_redis()
    pubsub = redis.pubsub()
    channel = progress_channel(chat_id)

    await pubsub.subscribe(channel)

    try:
        while True:
            message = await pubsub.get_message(
                ignore_subscribe_messages=True,
                timeout=30.0,
            )

            if message is None:
                continue

            if message["type"] != "message":
                continue

            data = message["data"]
            if isinstance(data, bytes):
                data = data.decode("utf-8")

            event = json.loads(data)
            yield format_sse(event)

            if event.get("type") in {"done", "error"}:
                break
    except asyncio.CancelledError:
        raise
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()


@router.post("/api/chat")
async def chat(request: ChatRequest) -> StreamingResponse:
    """Start the agent loop and stream progress events via SSE."""

    run_agent_loop.delay(
        chat_id=request.chat_id,
        user_id=request.user_id,
        message=request.message,
    )

    return StreamingResponse(
        relay_progress_stream(request.chat_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
