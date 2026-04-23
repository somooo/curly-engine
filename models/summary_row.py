"""Summary row model used by reporting/export phases."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class SummaryRow:
    badge: str
    name: str
    staff_type: str
    regular_target: int
    actual_shifts: int
    ot_count: int
    er_count: int
    full_weekend_off: bool
    max_consecutive_work: int
    max_consecutive_off: int
    warnings: list[str] = field(default_factory=list)
