# Contributing

## Setup

```bash
uv sync --extra dev
cp .env.example .env
```

## Checks

```bash
uvx ruff check .
uv run pytest
```

## Versioning

Single source of truth: `src/sn_calendar/__init__.py` → `__version__`  
(Hatch / `pyproject.toml` read it via `[tool.hatch.version]`.)

On each release:

1. Bump `__version__` (SemVer: patch / minor / major)
2. Sync registry metadata: `uv run python scripts/sync_registry_version.py`
3. Update `CHANGELOG.md`
4. Tag `vX.Y.Z` after merge to `main`

`tests/test_server.py` fails if `server.json` drifts from `__version__`.

## Conventions

- Keep **few** tools (prefer 2–4), outcome-oriented — not a thin wrapper over every API endpoint.
- Keep tool descriptions honest (anti tool-poisoning): purpose, side effects,
  output shape, failures, one example.
- Set `readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint`.
- Log to **stderr** only on stdio transport.
- Prefer Pydantic models for tool inputs and structured outputs.
- Raise `ToolError` with a retry hint + minimal valid example when the model can self-correct.
- Open a PR against `main`; squash merge when ready.

## Adding your first tool

The scaffold ships **no** tools or resources — empty FastMCP shell. Example:

```python
from mcp.server.fastmcp import Context, FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel

class HolidayOut(BaseModel):
    date: str
    name: str

@mcp.tool(
    name="sn_calendar_next_holiday",
    title="Next public holiday",
    structured_output=True,
    annotations=ToolAnnotations(
        title="Next public holiday",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    ),
)
async def sn_calendar_next_holiday(ctx: Context) -> HolidayOut:
    """Return the next public holiday (read-only).

    Failure: if the calendar source is down, raise ToolError with a retry hint.
    Example args: {}
    """
    await ctx.info("lookup next holiday")
    ...
```

Prefix tool names with `sn_calendar_` to avoid collisions when clients load many servers.

## Calling an HTTP API (optional)

The starter has **no** generic `API_KEY` / `API_BASE_URL`. When your domain needs an upstream:

1. Add env vars that match **your** API (e.g. `CALENDAR_API_URL`, `CALENDAR_API_KEY`).
2. Document them in `.env.example` and `server.json` `environmentVariables`.
3. Use `httpx` with an explicit timeout; retry only on 429 / 5xx / transport errors.
4. Never hard-code secrets; never put keys in tool descriptions.
5. Prefer aggregating / filtering **in the tool** — return a small answer, not raw dumps.

## Adding a write tool (optional)

1. Set `readOnlyHint=False` (and `destructiveHint` if irreversible).
2. Validate inputs with Pydantic (`extra="forbid"`).
3. Prefer `ctx.elicit(...)` before the side effect when the client supports it.
4. Document side effects + a minimal args example in the docstring.
5. Sandboxes that only call `readOnlyHint=True` tools will skip writes.
