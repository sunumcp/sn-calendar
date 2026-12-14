"""sn-calendar — Calendrier Sénégal.

Default transport is stdio (Cursor, Claude, VS Code).
MCP_TRANSPORT=http serves streamable HTTP (recommended for remote).
MCP_TRANSPORT=sse is legacy — prefer streamable-http.

Official MCP Registry ownership marker for PyPI (keep this line):
mcp-name: io.github.sunumcp/sn-calendar
"""

from __future__ import annotations

import logging
import os
import sys

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations

from sn_calendar import __version__
from sn_calendar.calendar_data import (
    is_holiday,
    list_holidays,
    next_holiday,
    parse_iso_date,
    today_dakar,
)
from sn_calendar.models import IsHolidayOut, ListHolidaysOut, NextHolidayOut

load_dotenv()

# Never print to stdout on stdio transport — that breaks JSON-RPC.
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger("sn-calendar")

mcp = FastMCP(
    "sn-calendar",
    instructions=(
        "Jours fériés officiels du Sénégal (package holidays, fr_SN). "
        "Préférer sn_calendar_list_holidays, sn_calendar_next_holiday, "
        "sn_calendar_is_holiday. Les fêtes musulmanes sont souvent estimées "
        "(±1 jour vs CONACOC)."
    ),
    host="127.0.0.1",
    port=8000,
)
mcp._mcp_server.version = __version__


def create_server() -> FastMCP:
    """Factory for `fastmcp run sn_calendar.server:create_server`."""
    return mcp


@mcp.tool(
    name="sn_calendar_list_holidays",
    title="List Senegal public holidays",
    structured_output=True,
    annotations=ToolAnnotations(
        title="List Senegal public holidays",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    ),
)
async def sn_calendar_list_holidays(
    ctx: Context,
    year: int | None = None,
) -> ListHolidaysOut:
    """List public holidays in Senegal for one year (Africa/Dakar).

    Uses the offline `holidays` package (country SN). Islamic dates are often
    estimated and may differ by ±1 day from CONACOC announcements.
    Output: year, count, holidays[{date, names, estimated}].
    Failure: ToolError if year is out of supported range.
    Example args: {"year": 2027}
    """
    y = today_dakar().year if year is None else year
    await ctx.info(f"list holidays SN {y}")
    try:
        items = list_holidays(y)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc
    log.info("list_holidays year=%s count=%s", y, len(items))
    return ListHolidaysOut(year=y, count=len(items), holidays=items)


@mcp.tool(
    name="sn_calendar_next_holiday",
    title="Next Senegal public holiday",
    structured_output=True,
    annotations=ToolAnnotations(
        title="Next Senegal public holiday",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    ),
)
async def sn_calendar_next_holiday(
    ctx: Context,
    after: str | None = None,
) -> NextHolidayOut:
    """Return the next Senegal public holiday on or after a date.

    Default `after` is today in Africa/Dakar. Searches up to a few years ahead.
    Output: after, holiday{date, names, estimated} or null.
    Failure: ToolError if `after` is not YYYY-MM-DD or year unsupported.
    Example args: {"after": "2027-03-01"}
    """
    day = today_dakar() if after is None else None
    try:
        if after is not None:
            day = parse_iso_date(after)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc
    assert day is not None
    await ctx.info(f"next holiday on/after {day.isoformat()}")
    try:
        found = next_holiday(day)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc
    log.info("next_holiday after=%s -> %s", day, found.date if found else None)
    return NextHolidayOut(after=day.isoformat(), holiday=found)


@mcp.tool(
    name="sn_calendar_is_holiday",
    title="Is this date a Senegal holiday?",
    structured_output=True,
    annotations=ToolAnnotations(
        title="Is this date a Senegal holiday?",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    ),
)
async def sn_calendar_is_holiday(
    ctx: Context,
    date: str,
) -> IsHolidayOut:
    """Check whether an ISO date is a public holiday in Senegal.

    Output: is_holiday, holiday{date, names, estimated} when true.
    Failure: ToolError if date is not YYYY-MM-DD or year unsupported.
    Example args: {"date": "2027-04-04"}
    """
    try:
        day = parse_iso_date(date)
        found = is_holiday(day)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc
    await ctx.info(f"is_holiday {day.isoformat()} -> {found is not None}")
    log.info("is_holiday date=%s -> %s", day, bool(found))
    return IsHolidayOut(
        date=day.isoformat(),
        is_holiday=found is not None,
        holiday=found,
    )


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("MCP_TRANSPORT", "stdio")
    if mode in {"http", "streamable-http"}:
        log.info("starting streamable-http on 127.0.0.1:8000")
        mcp.run(transport="streamable-http")
    elif mode == "sse":
        log.warning("SSE is legacy; prefer MCP_TRANSPORT=http (streamable-http)")
        mcp.run(transport="sse")
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
