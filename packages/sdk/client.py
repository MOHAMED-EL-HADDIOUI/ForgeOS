"""ForgeOS SDK stub — full client ships in Phase 3 alongside the CLI."""

from __future__ import annotations

import httpx


class ForgeOS:
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = "") -> None:
        self._client = httpx.Client(base_url=base_url, headers={"X-API-Key": api_key})

    def health(self) -> dict:
        return self._client.get("/health").json()
