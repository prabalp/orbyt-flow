"""Tavily web search fallback when knowledge base results are insufficient."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from tavily import TavilyClient

from core.config import get_settings

logger = logging.getLogger(__name__)


async def search(query: str, *, max_results: int = 5) -> list[dict[str, Any]]:
    """Search the web via Tavily and return normalized result snippets."""

    settings = get_settings()
    if not settings.tavily_api_key:
        logger.warning("TAVILY_API_KEY is not configured; skipping web search")
        return []

    return await asyncio.to_thread(
        _search_sync,
        query,
        settings.tavily_api_key,
        max_results,
    )


def _search_sync(query: str, api_key: str, max_results: int) -> list[dict[str, Any]]:
    try:
        client = TavilyClient(api_key=api_key)
        response = client.search(
            query=query,
            max_results=max_results,
            include_answer=True,
        )
    except Exception:
        logger.warning("Tavily search failed", exc_info=True)
        return []

    results: list[dict[str, Any]] = []

    answer = response.get("answer")
    if answer:
        results.append(
            {
                "title": "Tavily answer",
                "content": answer,
                "url": "",
                "score": 0.8,
            }
        )

    for item in response.get("results", []):
        results.append(
            {
                "title": item.get("title", ""),
                "content": item.get("content", ""),
                "url": item.get("url", ""),
                "score": float(item.get("score") or 0.5),
            }
        )

    return results[:max_results]
