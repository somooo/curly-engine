from datetime import date

from models.leave_request import LeaveRequest
from models.schedule_state import ScheduleState
from models.staff import Staff
from services.off_request_service import OffRequestService


def test_apply_off_request_marks_cell_when_empty():
    staff = Staff(name="Alice", badge="001", staff_type="REGULAR")
    work_date = date(2026, 4, 1)
    state = ScheduleState(
        sheet_name="Schedule",
        mode="DAY",
        dates=[work_date],
        day_names=["Wed"],
        codes=["ER"],
        staff=[staff],
        cells={("001", work_date): ""},
    )

    warnings = OffRequestService.apply_off_requests(
        state,
        [LeaveRequest(badge="001", start_date=work_date, end_date=work_date, leave_type="OFF")],
    )

    assert not warnings
    assert state.cells[("001", work_date)] == "OFF"
