"""In-memory schedule state for automation and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .staff import Staff


@dataclass(slots=True)
class ScheduleState:
    sheet_name: str
    mode: str
    dates: list[date]
    day_names: list[str]
    codes: list[str]
    staff: list[Staff]
    cells: dict[tuple[str, date], str] = field(default_factory=dict)
    locked_cells: set[tuple[str, date]] = field(default_factory=set)

    def get_cell(self, badge: str, work_date: date) -> str:
        return self.cells.get((badge, work_date), "")

    def set_cell(self, badge: str, work_date: date, value: str) -> None:
        self.cells[(badge, work_date)] = (value or "").strip()

    def has_staff_badge(self, badge: str) -> bool:
        return any(member.badge == badge for member in self.staff)
