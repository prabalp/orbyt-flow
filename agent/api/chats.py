"""Chats API — list and create chat sessions."""

from __future__ import annotations

from fastapi import APIRouter, status
from pydantic import BaseModel, Field

router = APIRouter(tags=["chats"])


class ChatSummary(BaseModel):
    """Summary representation of a chat session."""

    id: str
    title: str
    user_id: str
    created_at: str
    updated_at: str


class CreateChatRequest(BaseModel):
    """Request body for creating a new chat session."""

    user_id: str = Field(..., min_length=1)
    title: str | None = None


class CreateChatResponse(BaseModel):
    """Response returned after creating a chat session."""

    chat: ChatSummary


@router.get("/api/chats", response_model=list[ChatSummary])
async def list_chats(user_id: str) -> list[ChatSummary]:
    """Return all chat sessions for a user."""

    raise NotImplementedError


@router.post("/api/chats", response_model=CreateChatResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(request: CreateChatRequest) -> CreateChatResponse:
    """Create a new chat session."""

    raise NotImplementedError
