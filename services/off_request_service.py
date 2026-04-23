"""Apply off-request markers to schedule state."""

from __future__ import annotations

from models.leave_request import LeaveRequest
from models.schedule_state import ScheduleState
from services.excel_importer import expand_date_range


class OffRequestService:
    @staticmethod
    def apply_off_requests(schedule_state: ScheduleState, off_requests: list[LeaveRequest]) -> list[str]:
        warnings: list[str] = []
        schedule_dates = set(schedule_state.dates)

        for request in off_requests:
            if request.leave_type != "OFF":
                continue
            if not schedule_state.has_staff_badge(request.badge):
                warnings.append(f"Off request ignored for unknown badge {request.badge}.")
                continue

            for work_date in expand_date_range(request.start_date, request.end_date):
                if work_date not in schedule_dates:
                    continue

                key = (request.badge, work_date)
                current = schedule_state.cells.get(key, "")
                current_upper = current.upper()

                if current_upper == "VAC":
                    continue
                if key in schedule_state.locked_cells and current_upper not in {"OFF", "VAC"}:
                    warnings.append(
                        f"Off request not applied for {request.badge} on {work_date}: locked assignment '{current}'."
                    )
                    continue
                if current and current_upper not in {"OFF", "VAC"}:
                    warnings.append(
                        f"Off request not applied for {request.badge} on {work_date}: cell already has '{current}'."
                    )
                    continue

                schedule_state.cells[key] = "OFF"

        return warnings
