"""Claude API integration via the Anthropic SDK."""

from __future__ import annotations

from typing import Any


class LLMClient:
    """Wrapper around Anthropic Claude for agent reasoning and generation."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._client: Any = None

    async def connect(self) -> None:
        """Initialize the Anthropic async client."""

        raise NotImplementedError

    async def generate(
        self,
        *,
        system: str,
        messages: list[dict[str, str]],
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
    ) -> str:
        """Generate a completion from Claude and return the assistant text."""

        raise NotImplementedError

    async def generate_stream(
        self,
        *,
        system: str,
        messages: list[dict[str, str]],
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
    ):
        """Stream completion chunks from Claude."""

        raise NotImplementedError
        yield  # pragma: no cover
