"""Structured inputs/outputs for sn-calendar tools."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Holiday(BaseModel):
    """One public holiday occurrence (a date may appear once with several names)."""

    model_config = ConfigDict(extra="forbid")

    date: str = Field(description="ISO date YYYY-MM-DD (civil day in Africa/Dakar).")
    names: list[str] = Field(description="Holiday name(s) for that date (fr_SN).")
    estimated: bool = Field(
        description="True if at least one name is marked estimated (Islamic lunar, etc.)."
    )


class ListHolidaysOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    country: str = "SN"
    year: int
    count: int
    holidays: list[Holiday]
    note: str = (
        "Islamic dates from the holidays package are often estimated (±1 day vs CONACOC)."
    )


class NextHolidayOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    country: str = "SN"
    after: str = Field(description="Search starts on this ISO date (inclusive).")
    holiday: Holiday | None = Field(
        description="Next holiday on or after `after`, or null if none in range."
    )
    note: str = (
        "Islamic dates from the holidays package are often estimated (±1 day vs CONACOC)."
    )


class IsHolidayOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    country: str = "SN"
    date: str
    is_holiday: bool
    holiday: Holiday | None = None
    note: str = (
        "Islamic dates from the holidays package are often estimated (±1 day vs CONACOC)."
    )
