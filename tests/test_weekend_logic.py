from datetime import date

from models.schedule_state import ScheduleState
from models.staff import Staff
from services.validation_service import ValidationService


def test_night_mode_weekend_is_thursday_friday():
    staff = Staff(name="Alice", badge="001", staff_type="REGULAR")
    state = ScheduleState(
        sheet_name="Schedule",
        mode="NIGHT",
        dates=[date(2026, 4, 2), date(2026, 4, 3), date(2026, 4, 4)],
        day_names=["Thu", "Fri", "Sat"],
        codes=["ER"],
        staff=[staff],
        cells={("001", date(2026, 4, 2)): "", ("001", date(2026, 4, 3)): ""},
    )

    pairs = ValidationService._weekend_pairs(state)
    assert pairs == [(date(2026, 4, 2), date(2026, 4, 3))]
