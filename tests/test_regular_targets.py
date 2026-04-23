from datetime import date

from models.leave_request import LeaveRequest
from models.schedule_state import ScheduleState
from models.staff import Staff
from services.planner_service import PlannerService


def test_calculate_regular_targets_defaults_to_available_days():
    staff = Staff(name="Alice", badge="001", staff_type="REGULAR")
    schedule = ScheduleState(
        sheet_name="Schedule",
        mode="DAY",
        dates=[date(2026, 4, 1), date(2026, 4, 2), date(2026, 4, 3)],
        day_names=["Wed", "Thu", "Fri"],
        codes=["ER"],
        staff=[staff],
    )
    vacations = [LeaveRequest(badge="001", start_date=date(2026, 4, 2), end_date=date(2026, 4, 2), leave_type="VACATION")]

    PlannerService.calculate_regular_targets(schedule, planner_lookup={}, vacation_requests=vacations)

    assert staff.regular_target == 2
    assert staff.max_target >= staff.regular_target
