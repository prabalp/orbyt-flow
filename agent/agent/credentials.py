"""Nango OAuth integration for third-party credential management."""

from __future__ import annotations

from typing import Any

import httpx


class CredentialsClient:
    """Stub client for Nango REST API credential retrieval."""

    def __init__(self, secret_key: str, *, base_url: str = "https://api.nango.dev") -> None:
        self._secret_key = secret_key
        self._base_url = base_url.rstrip("/")
        self._client: httpx.AsyncClient | None = None

    async def connect(self) -> None:
        """Initialize the HTTP client with Nango authentication headers."""

        raise NotImplementedError

    async def disconnect(self) -> None:
        """Close the HTTP client."""

        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def get_connection(
        self,
        *,
        provider: str,
        connection_id: str,
    ) -> dict[str, Any]:
        """Fetch OAuth connection credentials for a provider."""

        raise NotImplementedError

    async def list_connections(self, *, user_id: str) -> list[dict[str, Any]]:
        """List available OAuth connections for a user."""

        raise NotImplementedError
