"""Tavily web search fallback when knowledge base results are insufficient."""

from __future__ import annotations

from typing import Any


class WebSearchClient:
    """Search the web via Tavily when RAG context is not enough."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._client: Any = None

    async def connect(self) -> None:
        """Initialize the Tavily client."""

        raise NotImplementedError

    async def search(
        self,
        query: str,
        *,
        max_results: int = 5,
    ) -> list[dict[str, Any]]:
        """Return web search result snippets relevant to the query."""

        raise NotImplementedError
