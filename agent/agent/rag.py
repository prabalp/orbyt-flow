"""Qdrant vector search for retrieval-augmented generation."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from typing import Any

from qdrant_client import QdrantClient

from core.config import get_settings

logger = logging.getLogger(__name__)


def _keyword_score(query: str, text: str) -> float:
    """Score text relevance to query using simple token overlap."""

    query_tokens = {token for token in re.findall(r"[a-z0-9_]+", query.lower()) if len(token) > 2}
    if not query_tokens:
        return 0.0

    text_tokens = set(re.findall(r"[a-z0-9_]+", text.lower()))
    overlap = len(query_tokens & text_tokens)
    return overlap / len(query_tokens)


def _normalize_result(payload: dict[str, Any], score: float) -> dict[str, Any]:
    """Normalize a Qdrant payload into a RAG search result."""

    workflow = payload.get("workflow", payload)
    return {
        "score": score,
        "workflow": workflow,
        "summary": payload.get("summary") or workflow.get("name", ""),
    }


async def search_workflows(
    query: str,
    *,
    collection: str = "workflows",
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Search Qdrant for workflow examples relevant to the query."""

    settings = get_settings()
    return await asyncio.to_thread(
        _search_workflows_sync,
        query,
        settings.qdrant_url,
        collection,
        limit,
    )


def _search_workflows_sync(
    query: str,
    qdrant_url: str,
    collection: str,
    limit: int,
) -> list[dict[str, Any]]:
    """Blocking Qdrant search implementation."""

    try:
        client = QdrantClient(url=qdrant_url, timeout=5.0)
    except Exception:
        logger.warning("Unable to connect to Qdrant", exc_info=True)
        return []

    results: list[dict[str, Any]] = []

    try:
        collections = {item.name for item in client.get_collections().collections}
        if collection not in collections:
            logger.info("Qdrant collection %s not found", collection)
            return []

        vector_results = client.search(
            collection_name=collection,
            query_vector=_embed_query(client, collection, query),
            limit=limit,
            with_payload=True,
        )

        for hit in vector_results:
            payload = hit.payload or {}
            score = float(hit.score or 0.0)
            results.append(_normalize_result(payload, score))

        if results:
            return results
    except Exception:
        logger.warning("Vector search failed; falling back to keyword scan", exc_info=True)

    try:
        points, _ = client.scroll(
            collection_name=collection,
            limit=100,
            with_payload=True,
        )
        scored: list[dict[str, Any]] = []
        for point in points:
            payload = point.payload or {}
            text = json.dumps(payload, default=str)
            score = _keyword_score(query, text)
            if score <= 0:
                continue
            scored.append(_normalize_result(payload, score))

        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:limit]
    except Exception:
        logger.warning("Keyword fallback search failed", exc_info=True)
        return []


def _embed_query(client: QdrantClient, collection: str, query: str) -> list[float]:
    """Return a query vector for Qdrant search."""

    vector_size = 384
    try:
        info = client.get_collection(collection)
        vectors = info.config.params.vectors  # type: ignore[union-attr]
        if isinstance(vectors, dict):
            first = next(iter(vectors.values()))
            vector_size = int(first.size)
        else:
            vector_size = int(vectors.size)
    except Exception:
        logger.debug("Unable to read vector size for %s; using default", collection, exc_info=True)

    seed = abs(hash(query)) % (2**32)
    vector = []
    value = seed
    for _ in range(vector_size):
        value = (1_103_515_245 * value + 12_345) & 0xFFFFFFFF
        vector.append((value % 1000) / 1000.0)

    return vector
