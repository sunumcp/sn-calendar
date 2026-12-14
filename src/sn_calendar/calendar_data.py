"""Senegal public holidays via the `holidays` package (offline rules)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

import holidays
from holidays.holiday_base import HolidayBase

from sn_calendar.models import Holiday

TZ = ZoneInfo("Africa/Dakar")
COUNTRY = "SN"
# Practical window for agent queries (holidays computes per year).
MIN_YEAR = 1964  # Senegal.start_year in holidays
MAX_YEAR_AHEAD = 5


def today_dakar() -> date:
    return datetime.now(TZ).date()


def _is_estimated_label(name: str) -> bool:
    lower = name.casefold()
    return "estimé" in lower or "estimated" in lower


def _names_for_day(raw: str | list[str]) -> list[str]:
    if isinstance(raw, list):
        return [str(n) for n in raw]
    parts = [p.strip() for p in str(raw).split(";")]
    return [p for p in parts if p]


def holiday_from_mapping(d: date, raw: str | list[str]) -> Holiday:
    names = _names_for_day(raw)
    return Holiday(
        date=d.isoformat(),
        names=names,
        estimated=any(_is_estimated_label(n) for n in names),
    )


def sn_holidays(year: int) -> HolidayBase:
    return holidays.country_holidays(COUNTRY, years=year, language="fr_SN")


def parse_iso_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            f"Invalid date {value!r}; use YYYY-MM-DD (example: {today_dakar().isoformat()})."
        ) from exc


def assert_year_supported(year: int) -> None:
    max_year = today_dakar().year + MAX_YEAR_AHEAD
    if year < MIN_YEAR or year > max_year:
        raise ValueError(
            f"Year {year} out of range; supported {MIN_YEAR}–{max_year} "
            f"(example: year={today_dakar().year})."
        )


def list_holidays(year: int) -> list[Holiday]:
    assert_year_supported(year)
    mapping = sn_holidays(year)
    return [holiday_from_mapping(d, mapping.get_list(d)) for d in sorted(mapping)]


def is_holiday(day: date) -> Holiday | None:
    assert_year_supported(day.year)
    mapping = sn_holidays(day.year)
    if day not in mapping:
        return None
    return holiday_from_mapping(day, mapping.get_list(day))


def next_holiday(after: date, *, search_years: int = 2) -> Holiday | None:
    """Return the next holiday on or after `after`, searching a few years ahead."""
    assert_year_supported(after.year)
    end_year = min(after.year + search_years, today_dakar().year + MAX_YEAR_AHEAD)
    for year in range(after.year, end_year + 1):
        mapping = sn_holidays(year)
        for d in sorted(mapping):
            if d >= after:
                return holiday_from_mapping(d, mapping.get_list(d))
    return None