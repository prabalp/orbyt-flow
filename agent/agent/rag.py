"""Qdrant vector search for retrieval-augmented generation."""

from __future__ import annotations

from typing import Any


class RAGRetriever:
    """Retrieve relevant workflow knowledge from a Qdrant collection."""

    def __init__(self, qdrant_url: str) -> None:
        self._qdrant_url = qdrant_url
        self._client: Any = None

    async def connect(self) -> None:
        """Initialize the Qdrant client."""

        raise NotImplementedError

    async def search(
        self,
        query: str,
        *,
        collection: str = "workflows",
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """Return the top matching documents for a natural-language query."""

        raise NotImplementedError
