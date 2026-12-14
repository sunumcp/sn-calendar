import asyncio
import json
import re
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from sn_calendar import __version__
from sn_calendar.calendar_data import is_holiday, list_holidays, next_holiday
from sn_calendar.server import (
    create_server,
    mcp,
    sn_calendar_is_holiday,
    sn_calendar_list_holidays,
    sn_calendar_next_holiday,
)

ROOT = Path(__file__).resolve().parents[1]


def test_server_name_and_version() -> None:
    assert mcp.name == "sn-calendar"
    assert mcp._mcp_server.version == __version__
    assert create_server() is mcp


def test_version_aligned_across_package_and_registry() -> None:
    init = (ROOT / "src/sn_calendar/__init__.py").read_text(encoding="utf-8")
    match = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', init, re.M)
    assert match is not None
    assert match.group(1) == __version__

    server = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    assert server["version"] == __version__
    assert server["packages"][0]["version"] == __version__



def test_list_tools_surface() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "sn_calendar_list_holidays",
        "sn_calendar_next_holiday",
        "sn_calendar_is_holiday",
    }
    assert asyncio.run(mcp.list_resources()) == []
    assert asyncio.run(mcp.list_prompts()) == []


def test_independence_day_2027() -> None:
    day = date(2027, 4, 4)
    hit = is_holiday(day)
    assert hit is not None
    assert any("Indépendance" in n for n in hit.names)


def test_list_holidays_2027_includes_fixed() -> None:
    items = list_holidays(2027)
    by_date = {h.date: h for h in items}
    assert "2027-01-01" in by_date
    assert "2027-04-04" in by_date
    assert "2027-12-25" in by_date
    assert items[0].date < items[-1].date


def test_next_holiday_after_new_year_2027() -> None:
    found = next_holiday(date(2027, 1, 1))
    assert found is not None
    assert found.date == "2027-01-01"


@pytest.mark.asyncio
async def test_tools_happy_path() -> None:
    ctx = AsyncMock()
    listed = await sn_calendar_list_holidays(ctx, year=2027)
    assert listed.country == "SN"
    assert listed.count == len(listed.holidays) > 0

    nxt = await sn_calendar_next_holiday(ctx, after="2027-04-04")
    assert nxt.holiday is not None
    assert nxt.holiday.date == "2027-04-04"

    check = await sn_calendar_is_holiday(ctx, date="2027-04-04")
    assert check.is_holiday is True
    assert check.holiday is not None

    ordinary = await sn_calendar_is_holiday(ctx, date="2027-04-05")
    assert ordinary.is_holiday is False
    assert ordinary.holiday is None


@pytest.mark.asyncio
async def test_is_holiday_bad_date() -> None:
    from mcp.server.fastmcp.exceptions import ToolError

    ctx = AsyncMock()
    with pytest.raises(ToolError, match="YYYY-MM-DD"):
        await sn_calendar_is_holiday(ctx, date="04-04-2027")
