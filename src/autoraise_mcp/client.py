"""Thin HTTP client for the AutoRaise MCP API (autoraise.app/api/mcp/v1)."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://app.autoraise.app"


class AutoRaiseError(RuntimeError):
    """Raised when the AutoRaise API returns an error."""


class AutoRaiseClient:
    """Minimal client. Reads the API key + base URL from the environment.

    Env:
      AUTORAISE_API_KEY  (required)  the customer's ark_live_… key
      AUTORAISE_API_URL  (optional)  override base URL (self-hosted / staging)
    """

    def __init__(self, api_key: str | None = None, base_url: str | None = None):
        self.api_key = api_key or os.environ.get("AUTORAISE_API_KEY", "")
        self.base_url = (base_url or os.environ.get("AUTORAISE_API_URL") or DEFAULT_BASE_URL).rstrip("/")
        if not self.api_key:
            raise AutoRaiseError(
                "AUTORAISE_API_KEY is not set. Generate a key in AutoRaise → "
                "Settings → Claude / API Access, then add it to your MCP config."
            )

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
        }

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}/api/mcp/v1{path}"
        try:
            with httpx.Client(timeout=30) as client:
                resp = client.request(method, url, headers=self._headers(), **kwargs)
        except httpx.HTTPError as exc:  # network-level failure
            raise AutoRaiseError(f"Could not reach AutoRaise: {exc}") from exc

        # Try to parse a JSON body either way for a useful error message.
        body: Any
        try:
            body = resp.json()
        except Exception:
            body = {"error": resp.text[:300]}

        if resp.status_code >= 400:
            msg = body.get("message") or body.get("error") or f"HTTP {resp.status_code}"
            if resp.status_code == 401:
                msg = f"Authentication failed ({msg}). Check your AUTORAISE_API_KEY."
            elif resp.status_code == 403:
                msg = f"Permission denied ({msg}). Your key may lack the required scope."
            raise AutoRaiseError(msg)
        return body

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", path, params=params)

    def patch(self, path: str, json: dict[str, Any] | None = None) -> Any:
        return self._request("PATCH", path, json=json)
