# autoraise-mcp

An [MCP](https://modelcontextprotocol.io) server that lets you use your **AutoRaise** fundraising data from Claude (Claude Desktop or Claude Code).

Ask Claude things like *"how are my outreach campaigns doing?"*, *"show me investor replies I haven't read"*, or *"which investors on my shortlist are the best fit?"* — and Claude reads it straight from your AutoRaise account.

You only ever see **your own** data: every request is authenticated by your personal API key and scoped to your account by AutoRaise's database-level security.

## 1. Get an API key

In AutoRaise, go to **Settings → My Account → Claude / API Access** and generate a key. Copy it — it's shown only once. It looks like `ark_live_…`.

## 2. Add it to Claude

### Claude Code (one command)

```bash
claude mcp add autoraise -e AUTORAISE_API_KEY=ark_live_xxx -- uvx --from git+https://github.com/AZ42069/autoraise-mcp autoraise-mcp
```

### Claude Desktop

Add this to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "autoraise": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/AZ42069/autoraise-mcp", "autoraise-mcp"],
      "env": { "AUTORAISE_API_KEY": "ark_live_xxx" }
    }
  }
}
```

(`uvx` comes with [uv](https://docs.astral.sh/uv/). If you'd rather use pip: `pip install git+https://github.com/AZ42069/autoraise-mcp` and use `"command": "autoraise-mcp"`.)

> Coming soon: a PyPI release so the command shortens to `uvx autoraise-mcp`.

Restart Claude and the AutoRaise tools will be available.

## Tools

| Tool | What it does |
|---|---|
| `get_raise_summary` | Company + raise overview (type, target, close date, stage) |
| `list_campaigns` | Cold-email and LinkedIn campaigns with their counters |
| `list_leads` | Investor replies received (filter by unread) |
| `list_investors` | Your curated investor shortlist with fit scores |
| `list_domains` | Outreach sending domains + warming status |
| `update_lead` | Mark a reply read/unread or starred |

## Configuration

| Env var | Required | Default | Purpose |
|---|---|---|---|
| `AUTORAISE_API_KEY` | yes | — | Your `ark_live_…` key |
| `AUTORAISE_API_URL` | no | `https://app.autoraise.app` | Override for self-hosted / staging |

## Security

- Your key authenticates as you and only you. AutoRaise enforces tenant isolation at the database layer (Postgres RLS) — this server cannot reach any other customer's data.
- Treat your key like a password. If it leaks, revoke it in **Settings → Claude / API Access** and generate a new one.

## License

MIT
