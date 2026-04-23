"""Regular/max target calculation based on planner and leaves."""

from __future__ import annotations

from collections import defaultdict

from models.leave_request import LeaveRequest
from models.schedule_state import ScheduleState
from services.excel_importer import expand_date_range


class PlannerService:
    @staticmethod
    def calculate_regular_targets(
        schedule_state: ScheduleState,
        planner_lookup: dict[str, dict[str, int]],
        vacation_requests: list[LeaveRequest],
    ) -> list[str]:
        warnings: list[str] = []

        schedule_dates = set(schedule_state.dates)
        vacation_days_by_badge: dict[str, set] = defaultdict(set)

        for request in vacation_requests:
            if request.leave_type != "VACATION":
                continue
            for day in expand_date_range(request.start_date, request.end_date):
                if day in schedule_dates:
                    vacation_days_by_badge[request.badge].add(day)

        for staff in schedule_state.staff:
            planner_row = planner_lookup.get(staff.badge, {})
            available_days = len(schedule_state.dates) - len(vacation_days_by_badge.get(staff.badge, set()))
            available_days = max(available_days, 0)

            planner_regular = planner_row.get("regular_target", 0)
            planner_max = planner_row.get("max_target", 0)

            if planner_regular > 0:
                regular_target = planner_regular
            else:
                regular_target = available_days
                warnings.append(
                    f"Planner regular target missing for {staff.badge}; defaulted to available days ({available_days})."
                )

            if regular_target > available_days:
                warnings.append(
                    f"Regular target for {staff.badge} ({regular_target}) exceeds available days ({available_days}); clipped."
                )
                regular_target = available_days

            if planner_max and planner_max > 0:
                max_target = max(planner_max, regular_target)
            else:
                max_target = max(regular_target, regular_target + 4)
                warnings.append(
                    f"Planner max target missing for {staff.badge}; defaulted to {max_target}."
                )

            staff.regular_target = int(regular_target)
            staff.max_target = int(max_target)

        return warnings
