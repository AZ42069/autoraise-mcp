"""AutoRaise MCP server.

Exposes the customer's own AutoRaise data to Claude as MCP tools. Every call
is authenticated by the customer's API key and scoped to their tenant by the
AutoRaise backend (Postgres RLS) — this server can only ever see the data the
key's owner can see.

Run over stdio (how Claude Desktop / Claude Code launch it):
    autoraise-mcp
or:
    python -m autoraise_mcp
"""

from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from autoraise_mcp.client import AutoRaiseClient, AutoRaiseError

mcp = FastMCP("autoraise")


def _client() -> AutoRaiseClient:
    # Constructed per-call so a missing key surfaces as a clean tool error
    # rather than crashing the server at startup.
    return AutoRaiseClient()


def _fmt(data: Any) -> str:
    return json.dumps(data, indent=2, default=str)


@mcp.tool()
def get_raise_summary() -> str:
    """Get a high-level summary of your raise: company, raise type, target
    amount, close date, use of proceeds, and stage."""
    try:
        return _fmt(_client().get("/raise"))
    except AutoRaiseError as e:
        return f"Error: {e}"


@mcp.tool()
def list_campaigns() -> str:
    """List your outreach campaigns — both cold email and LinkedIn — with their
    current counters (sent, accepted, replied)."""
    try:
        return _fmt(_client().get("/campaigns"))
    except AutoRaiseError as e:
        return f"Error: {e}"


@mcp.tool()
def list_leads(limit: int = 50, unread_only: bool = False) -> str:
    """List investor replies (leads) received, newest first.

    Args:
        limit: max number to return (1-100, default 50).
        unread_only: if true, only return unread replies.
    """
    params: dict[str, Any] = {"limit": max(1, min(limit, 100))}
    if unread_only:
        params["unread"] = "1"
    try:
        return _fmt(_client().get("/leads", params=params))
    except AutoRaiseError as e:
        return f"Error: {e}"


@mcp.tool()
def list_investors(limit: int = 100) -> str:
    """List your curated investor shortlist for this raise (firm, contact, fit
    score + rationale, check size, focus). Sorted by fit score.

    Args:
        limit: max number to return (1-200, default 100).
    """
    params = {"limit": max(1, min(limit, 200))}
    try:
        return _fmt(_client().get("/investors", params=params))
    except AutoRaiseError as e:
        return f"Error: {e}"


@mcp.tool()
def list_domains() -> str:
    """List your outreach sending domains and their warming status."""
    try:
        return _fmt(_client().get("/domains"))
    except AutoRaiseError as e:
        return f"Error: {e}"


@mcp.tool()
def update_lead(lead_id: str, is_read: bool | None = None, is_starred: bool | None = None) -> str:
    """Update a lead (investor reply): mark it read/unread and/or starred.

    Args:
        lead_id: the lead's id (from list_leads).
        is_read: set the read state (optional).
        is_starred: set the starred state (optional).
    """
    payload: dict[str, Any] = {}
    if is_read is not None:
        payload["is_read"] = is_read
    if is_starred is not None:
        payload["is_starred"] = is_starred
    if not payload:
        return "Error: provide is_read and/or is_starred."
    try:
        return _fmt(_client().patch(f"/leads/{lead_id}", json=payload))
    except AutoRaiseError as e:
        return f"Error: {e}"


def main() -> None:
    """Console-script entry point. Serves over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
