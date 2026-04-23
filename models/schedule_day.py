"""Schedule-day helper model placeholder for later phases."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(slots=True)
class ScheduleDay:
    work_date: date
    day_name: str
