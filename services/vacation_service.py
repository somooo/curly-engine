"""Apply vacation markers to schedule state."""

from __future__ import annotations

from models.leave_request import LeaveRequest
from models.schedule_state import ScheduleState
from services.excel_importer import expand_date_range


class VacationService:
    @staticmethod
    def apply_vacations(schedule_state: ScheduleState, vacation_requests: list[LeaveRequest]) -> list[str]:
        warnings: list[str] = []
        schedule_dates = set(schedule_state.dates)

        for request in vacation_requests:
            if request.leave_type != "VACATION":
                continue
            if not schedule_state.has_staff_badge(request.badge):
                warnings.append(f"Vacation request ignored for unknown badge {request.badge}.")
                continue

            for work_date in expand_date_range(request.start_date, request.end_date):
                if work_date not in schedule_dates:
                    continue

                key = (request.badge, work_date)
                current = schedule_state.cells.get(key, "")
                if key in schedule_state.locked_cells and current.upper() not in {"VAC", "OFF"}:
                    warnings.append(
                        f"Vacation not applied for {request.badge} on {work_date}: locked assignment '{current}'."
                    )
                    continue

                schedule_state.cells[key] = "VAC"

        return warnings
