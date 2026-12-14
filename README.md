# Calendrier Sénégal

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-0E5A43?style=flat-square)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-stdio%20%7C%20HTTP-2DD4A8?style=flat-square)](https://modelcontextprotocol.io)
[![GitHub](https://img.shields.io/badge/github-sunumcp%2Fsn--calendar-181717?style=flat-square&logo=github)](https://github.com/sunumcp/sn-calendar)

> Jours fériés et fêtes au Sénégal.

---

## About

**Calendrier Sénégal** is a [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server.
MCP clients such as Claude Desktop, Cursor, and VS Code connect over **stdio** (default).
Remote deploys can use streamable HTTP.

| | |
|---|---|
| Catalogue | `sn.calendar` · `SN` · `calendrier` |
| Registry | `io.github.sunumcp/sn-calendar` |
| Runtime | Python 3.12+ · [uv](https://docs.astral.sh/uv/) |

### Key features

| | |
|---|---|
| **01** | **stdio first** — works with Claude Desktop, Cursor, and VS Code out of the box |
| **02** | **Three read-only tools** — list / next / is-holiday for Senegal |
| **03** | **Offline data** — `holidays` package (SN, fr_SN); no API key |
| **04** | **Honest about estimates** — Islamic dates often ±1 day vs CONACOC |

### Use cases

| | |
|---|---|
| **01** | Ask an agent if a date is a public holiday in Senegal |
| **02** | Get the next fête légale from today (Africa/Dakar) |
| **03** | List all public holidays for a given year |

---

## README

### Quickstart with Claude Desktop

1. Install [uv](https://docs.astral.sh/uv/) if needed: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Clone this repo and sync:

```bash
git clone https://github.com/sunumcp/sn-calendar.git
cd sn-calendar
uv sync --extra dev
```

3. Add the server to Claude Desktop — edit
   `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "sn-calendar": {
      "command": "env",
      "args": [
        "-u",
        "VIRTUAL_ENV",
        "uv",
        "run",
        "--directory",
        "/absolute/path/to/sn-calendar",
        "sn-calendar"
      ]
    }
  }
}
```

Replace `/absolute/path/to/sn-calendar` with your clone path (e.g. after
`git clone https://github.com/sunumcp/sn-calendar.git`).

4. Quit Claude Desktop completely (Cmd+Q) and reopen. You should see
   `sn_calendar_list_holidays`, `sn_calendar_next_holiday`, and `sn_calendar_is_holiday`.

### Other MCP clients

**Cursor** — `~/.cursor/mcp.json` (or project `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "sn-calendar": {
      "command": "env",
      "args": [
        "-u",
        "VIRTUAL_ENV",
        "uv",
        "run",
        "--directory",
        "/absolute/path/to/sn-calendar",
        "sn-calendar"
      ]
    }
  }
}
```

**VS Code** — `.vscode/mcp.json`:

```json
{
  "servers": {
    "sn-calendar": {
      "type": "stdio",
      "command": "env",
      "args": [
        "-u",
        "VIRTUAL_ENV",
        "uv",
        "run",
        "--directory",
        "/absolute/path/to/sn-calendar",
        "sn-calendar"
      ]
    }
  }
}
```

**Terminal (stdio smoke):**

```bash
uv run sn-calendar
```

**HTTP (optional):**

```bash
MCP_TRANSPORT=http uv run sn-calendar   # http://127.0.0.1:8000/mcp
```

### Surface

| Tool | Role |
|------|------|
| `sn_calendar_list_holidays` | Public holidays for a year (default: current year, Africa/Dakar) |
| `sn_calendar_next_holiday` | Next holiday on/after a date (default: today) |
| `sn_calendar_is_holiday` | Whether an ISO date is a public holiday |

Data: Python [`holidays`](https://pypi.org/project/holidays/) (`country="SN"`, `fr_SN`). Offline — no API key.
Islamic lunar dates are often **estimated** (±1 day vs CONACOC).

### Example questions for an agent

- “Liste les jours fériés au Sénégal en 2027.”
- “Quel est le prochain jour férié au Sénégal ?”
- “Le 4 avril 2027 est-il férié au Sénégal ?”

### Configuration

```bash
cp .env.example .env
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `MCP_TRANSPORT` | `stdio` | `stdio` · `http` · `sse` (legacy) |

### Development

```bash
uv sync --extra dev
uv run pytest
uvx ruff check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

### Project layout

```text
src/sn_calendar/server.py         # FastMCP tools
src/sn_calendar/calendar_data.py  # holidays SN helpers
src/sn_calendar/models.py         # Pydantic I/O
tests/
server.json
.env.example
.github/workflows/ci.yml
```

### Versioning

Bump `src/sn_calendar/__init__.py` → `__version__`, then:

```bash
uv run python scripts/sync_registry_version.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md).

### Publish

1. Source: [github.com/sunumcp/sn-calendar](https://github.com/sunumcp/sn-calendar)  
2. Submit via SunuMCP **Publier** (or `sunumcp publish` when wired)  
3. For the official MCP Registry, keep `server.json` (stdio) or set a remote URL from `server.http.json.example`  

Registry description max **100** characters: `Jours fériés et fêtes au Sénégal.`

---

## FAQ

**Are Islamic holiday dates exact?**  
Often not. The `holidays` package marks many as *(estimé)*. Official SN dates
are confirmed by CONACOC closer to each feast — treat estimates as ±1 day.

**Why is the default transport stdio?**  
Local MCP clients spawn the server as a subprocess and speak JSON-RPC on stdin/stdout.
That is the usual path for Claude Desktop and Cursor.

**Can I run it over HTTP?**  
Yes: `MCP_TRANSPORT=http uv run sn-calendar` serves streamable HTTP on `127.0.0.1:8000/mcp`.
Prefer that over legacy SSE for new remotes.

**Why prefix tool names with `sn_calendar_`?**  
Clients often load many MCP servers at once. A unique prefix avoids name collisions in `tools/list`.

**Where do write tools / elicitation go?**  
See [CONTRIBUTING.md](CONTRIBUTING.md).

**Python version?**  
3.12 or newer. Managed with `uv`.

---

## License

[MIT](LICENSE) · © 2026
