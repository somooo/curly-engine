"""Validation checks for imported/annotated schedule state."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from models.schedule_state import ScheduleState


@dataclass(slots=True)
class ValidationIssue:
    severity: str
    message: str
    badge: str | None = None
    work_date: date | None = None
    code: str | None = None


class ValidationService:
    @staticmethod
    def validate(schedule_state: ScheduleState) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        if not schedule_state.codes:
            issues.append(
                ValidationIssue(
                    severity="error",
                    message="No assignment codes found in row 2.",
                )
            )

        if len(schedule_state.dates) != len(schedule_state.day_names):
            issues.append(
                ValidationIssue(
                    severity="error",
                    message="Day-name count does not match date count.",
                )
            )

        if schedule_state.mode not in {"DAY", "NIGHT"}:
            issues.append(
                ValidationIssue(
                    severity="warning",
                    message=f"Unknown schedule mode '{schedule_state.mode}'.",
                )
            )

        issues.extend(ValidationService._validate_code_coverage(schedule_state))
        issues.extend(ValidationService._validate_targets(schedule_state))
        issues.extend(ValidationService._validate_work_streaks(schedule_state))
        issues.extend(ValidationService._validate_weekend_off(schedule_state))
        issues.extend(ValidationService._validate_locked_conflicts(schedule_state))

        return issues

    @staticmethod
    def _validate_code_coverage(schedule_state: ScheduleState) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        for work_date in schedule_state.dates:
            code_counts = {code: 0 for code in schedule_state.codes}
            for staff in schedule_state.staff:
                value = schedule_state.cells.get((staff.badge, work_date), "")
                normalized = value.strip().upper()
                if not normalized or normalized in {"OFF", "VAC"}:
                    continue
                if normalized in code_counts:
                    code_counts[normalized] += 1

            for code, count in code_counts.items():
                if count == 0:
                    issues.append(
                        ValidationIssue(
                            severity="warning",
                            message="Assignment code not covered for date.",
                            work_date=work_date,
                            code=code,
                        )
                    )
                elif count > 1:
                    issues.append(
                        ValidationIssue(
                            severity="error",
                            message="Assignment code appears multiple times on date.",
                            work_date=work_date,
                            code=code,
                        )
                    )

        return issues

    @staticmethod
    def _validate_targets(schedule_state: ScheduleState) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        for staff in schedule_state.staff:
            actual_shifts = 0
            for work_date in schedule_state.dates:
                value = schedule_state.cells.get((staff.badge, work_date), "")
                normalized = value.strip().upper()
                if normalized and normalized not in {"OFF", "VAC"}:
                    actual_shifts += 1

            if actual_shifts < staff.regular_target:
                issues.append(
                    ValidationIssue(
                        severity="warning",
                        message=f"Actual shifts ({actual_shifts}) below regular target ({staff.regular_target}).",
                        badge=staff.badge,
                    )
                )
            if staff.max_target and actual_shifts > staff.max_target:
                issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"Actual shifts ({actual_shifts}) exceed max target ({staff.max_target}).",
                        badge=staff.badge,
                    )
                )

        return issues

    @staticmethod
    def _validate_work_streaks(schedule_state: ScheduleState) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        for staff in schedule_state.staff:
            streak = 0
            max_streak = 0

            for work_date in schedule_state.dates:
                value = schedule_state.cells.get((staff.badge, work_date), "")
                if ValidationService._is_assigned(value):
                    streak += 1
                    max_streak = max(max_streak, streak)
                else:
                    streak = 0

            if max_streak > 6:
                issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"Duty streak exceeds 6 days ({max_streak}).",
                        badge=staff.badge,
                    )
                )

        return issues

    @staticmethod
    def _validate_weekend_off(schedule_state: ScheduleState) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        weekend_pairs = ValidationService._weekend_pairs(schedule_state)

        if not weekend_pairs:
            return issues

        for staff in schedule_state.staff:
            full_weekend_off = False
            for first_day, second_day in weekend_pairs:
                first_value = schedule_state.cells.get((staff.badge, first_day), "")
                second_value = schedule_state.cells.get((staff.badge, second_day), "")
                if not ValidationService._is_assigned(first_value) and not ValidationService._is_assigned(second_value):
                    full_weekend_off = True
                    break

            if not full_weekend_off:
                issues.append(
                    ValidationIssue(
                        severity="warning",
                        message="No full weekend off detected.",
                        badge=staff.badge,
                    )
                )

        return issues

    @staticmethod
    def _validate_locked_conflicts(schedule_state: ScheduleState) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        for badge, work_date in schedule_state.locked_cells:
            value = schedule_state.cells.get((badge, work_date), "").strip().upper()
            if value in {"VAC", "OFF"}:
                issues.append(
                    ValidationIssue(
                        severity="warning",
                        message="Locked assignment now contains leave marker.",
                        badge=badge,
                        work_date=work_date,
                    )
                )

        return issues

    @staticmethod
    def _weekend_pairs(schedule_state: ScheduleState) -> list[tuple[date, date]]:
        dates_set = set(schedule_state.dates)
        sorted_dates = sorted(dates_set)

        if schedule_state.mode == "DAY":
            start_weekday = 4  # Friday
        else:
            start_weekday = 3  # Thursday for NIGHT mode

        pairs: list[tuple[date, date]] = []
        for day in sorted_dates:
            if day.weekday() != start_weekday:
                continue
            second = day + timedelta(days=1)
            if second in dates_set:
                pairs.append((day, second))

        return pairs

    @staticmethod
    def _is_assigned(value: str) -> bool:
        normalized = (value or "").strip().upper()
        return bool(normalized and normalized not in {"OFF", "VAC"})
