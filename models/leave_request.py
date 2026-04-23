"""Leave request model used by vacation/off flows."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(slots=True)
class LeaveRequest:
    badge: str
    start_date: date
    end_date: date
    leave_type: str
