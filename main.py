"""CLI entry point for Phase 1 schedule import pipeline."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from services.excel_importer import ExcelImporter
from services.off_request_service import OffRequestService
from services.planner_service import PlannerService
from services.vacation_service import VacationService
from services.validation_service import ValidationService


def _actual_shift_count(schedule_state, badge: str) -> int:
    count = 0
    for work_date in schedule_state.dates:
        value = schedule_state.cells.get((badge, work_date), "")
        normalized = str(value).strip().upper()
        if normalized and normalized not in {"OFF", "VAC"}:
            count += 1
    return count


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RT Schedule Automation - Phase 1 CLI")
    parser.add_argument("workbook", type=Path, help="Path to source Excel workbook")
    parser.add_argument("--schedule-sheet", default="Schedule", help="Schedule sheet name")
    parser.add_argument("--vacation-sheet", default="Vacation", help="Vacation sheet name")
    parser.add_argument("--off-sheet", default="Off Request", help="Off-request sheet name")
    parser.add_argument("--planner-sheet", default="v_planner", help="Planner sheet name")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    importer = ExcelImporter(
        workbook_path=args.workbook,
        schedule_sheet=args.schedule_sheet,
        vacation_sheet=args.vacation_sheet,
        off_request_sheet=args.off_sheet,
        planner_sheet=args.planner_sheet,
    )

    imported = importer.load()
    schedule_state = imported.schedule_state

    planner_warnings = PlannerService.calculate_regular_targets(
        schedule_state=schedule_state,
        planner_lookup=imported.planner_lookup,
        vacation_requests=imported.vacation_requests,
    )
    vacation_warnings = VacationService.apply_vacations(schedule_state, imported.vacation_requests)
    off_warnings = OffRequestService.apply_off_requests(schedule_state, imported.off_requests)

    validation_issues = ValidationService.validate(schedule_state)

    print("=" * 80)
    print("RT Schedule Automation - Phase 1 Summary")
    print("=" * 80)
    print(f"Workbook: {args.workbook}")
    print(f"Mode: {schedule_state.mode}")
    print(f"Sheet: {schedule_state.sheet_name}")
    print(f"Dates parsed: {len(schedule_state.dates)}")
    print(f"Staff parsed: {len(schedule_state.staff)}")
    print(f"Required codes (row 2): {', '.join(schedule_state.codes) if schedule_state.codes else 'None'}")
    print()

    print("Per-staff targets")
    print("-" * 80)
    for staff in schedule_state.staff:
        actual = _actual_shift_count(schedule_state, staff.badge)
        print(
            f"{staff.badge:<12} {staff.name:<24} "
            f"type={staff.staff_type:<7} regular={staff.regular_target:<3} "
            f"max={staff.max_target:<3} actual={actual:<3}"
        )

    print()
    print("Warnings / Validation")
    print("-" * 80)
    all_warnings = imported.import_warnings + planner_warnings + vacation_warnings + off_warnings
    severity_counter = Counter(issue.severity for issue in validation_issues)

    if not all_warnings and not validation_issues:
        print("No warnings detected.")
    else:
        for warning in all_warnings:
            print(f"[WARN] {warning}")
        for issue in validation_issues:
            location = []
            if issue.badge:
                location.append(f"badge={issue.badge}")
            if issue.work_date:
                location.append(f"date={issue.work_date.isoformat()}")
            if issue.code:
                location.append(f"code={issue.code}")
            suffix = f" ({', '.join(location)})" if location else ""
            print(f"[{issue.severity.upper()}] {issue.message}{suffix}")

    print()
    print(
        "Validation counts:",
        ", ".join(f"{severity}={count}" for severity, count in sorted(severity_counter.items())) or "none",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
