"""Excel importer for schedule, leave, and planner sheets."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
from dateutil import parser as date_parser
from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel

from models.leave_request import LeaveRequest
from models.schedule_state import ScheduleState
from models.staff import Staff, infer_staff_type


@dataclass(slots=True)
class ImportedWorkbook:
    schedule_state: ScheduleState
    vacation_requests: list[LeaveRequest]
    off_requests: list[LeaveRequest]
    planner_lookup: dict[str, dict[str, int]]
    import_warnings: list[str] = field(default_factory=list)


class ExcelImporter:
    """Reads a workbook into in-memory schedule objects."""

    def __init__(
        self,
        workbook_path: Path,
        schedule_sheet: str,
        vacation_sheet: str,
        off_request_sheet: str,
        planner_sheet: str,
    ) -> None:
        self.workbook_path = Path(workbook_path)
        self.schedule_sheet = schedule_sheet
        self.vacation_sheet = vacation_sheet
        self.off_request_sheet = off_request_sheet
        self.planner_sheet = planner_sheet

    def load(self) -> ImportedWorkbook:
        workbook = load_workbook(self.workbook_path, data_only=True)
        warnings: list[str] = []

        schedule_state = self._parse_schedule_sheet(workbook, warnings)
        vacation_requests = self._parse_leave_sheet("VACATION", warnings)
        off_requests = self._parse_leave_sheet("OFF", warnings)
        planner_lookup = self._parse_planner_sheet(warnings)

        return ImportedWorkbook(
            schedule_state=schedule_state,
            vacation_requests=vacation_requests,
            off_requests=off_requests,
            planner_lookup=planner_lookup,
            import_warnings=warnings,
        )

    def _parse_schedule_sheet(self, workbook, warnings: list[str]) -> ScheduleState:
        if self.schedule_sheet not in workbook.sheetnames:
            raise ValueError(f"Schedule sheet not found: {self.schedule_sheet}")

        ws = workbook[self.schedule_sheet]
        raw_mode = str(ws["B3"].value or "DAY").strip().upper()
        mode = raw_mode if raw_mode in {"DAY", "NIGHT"} else "DAY"
        if raw_mode not in {"DAY", "NIGHT"}:
            warnings.append(f"Unknown mode '{raw_mode}' in B3. Defaulting to DAY.")

        date_columns: list[int] = []
        dates: list[date] = []
        day_names: list[str] = []

        for column_idx in range(3, ws.max_column + 1):
            parsed_date = _to_date(ws.cell(row=4, column=column_idx).value)
            if not parsed_date:
                continue
            date_columns.append(column_idx)
            dates.append(parsed_date)
            day_names.append(str(ws.cell(row=3, column=column_idx).value or "").strip())

        if not dates:
            warnings.append("No schedule dates found in row 4.")

        codes: list[str] = []
        seen_codes: set[str] = set()
        for column_idx in date_columns:
            value = str(ws.cell(row=2, column=column_idx).value or "").strip()
            if not value:
                continue
            if value not in seen_codes:
                seen_codes.add(value)
                codes.append(value)

        staff: list[Staff] = []
        cells: dict[tuple[str, date], str] = {}
        locked_cells: set[tuple[str, date]] = set()

        for row_idx in range(5, ws.max_row + 1):
            name = str(ws.cell(row=row_idx, column=1).value or "").strip()
            badge = str(ws.cell(row=row_idx, column=2).value or "").strip()

            # Skip visual separators and trailing empty rows.
            if not name and not badge:
                continue
            if not badge:
                warnings.append(f"Row {row_idx} has name '{name}' but missing badge. Skipped.")
                continue

            member = Staff(name=name, badge=badge, staff_type=infer_staff_type(name))
            staff.append(member)

            for column_idx, work_date in zip(date_columns, dates):
                raw_value = ws.cell(row=row_idx, column=column_idx).value
                cell_value = str(raw_value or "").strip()
                key = (badge, work_date)
                cells[key] = cell_value

                if cell_value and cell_value.upper() not in {"VAC", "OFF"}:
                    locked_cells.add(key)

        return ScheduleState(
            sheet_name=self.schedule_sheet,
            mode=mode,
            dates=dates,
            day_names=day_names,
            codes=codes,
            staff=staff,
            cells=cells,
            locked_cells=locked_cells,
        )

    def _parse_leave_sheet(self, leave_type: str, warnings: list[str]) -> list[LeaveRequest]:
        sheet_name = self.vacation_sheet if leave_type == "VACATION" else self.off_request_sheet
        if not self.workbook_path.exists():
            raise FileNotFoundError(self.workbook_path)

        try:
            frame = pd.read_excel(self.workbook_path, sheet_name=sheet_name)
        except ValueError:
            warnings.append(f"Leave sheet not found: {sheet_name}")
            return []

        if frame.empty:
            return []

        columns = {_normalize_column_name(column): column for column in frame.columns}
        badge_col = _pick_column(columns, ["badge", "employee_badge", "emp_badge", "id", "employee_id"])
        start_col = _pick_column(columns, ["start_date", "start", "from_date", "from", "date"])
        end_col = _pick_column(columns, ["end_date", "end", "to_date", "to"])

        if not badge_col or not start_col:
            warnings.append(
                f"{sheet_name}: expected columns for badge/start date were not found. "
                "Expected headers like 'badge', 'start_date', 'end_date'."
            )
            return []

        requests: list[LeaveRequest] = []
        for idx, row in frame.iterrows():
            badge = str(row.get(badge_col) or "").strip()
            if not badge:
                continue

            start_date = _to_date(row.get(start_col))
            end_date = _to_date(row.get(end_col)) if end_col else start_date
            if not start_date:
                warnings.append(f"{sheet_name}: row {idx + 2} has invalid start date for badge {badge}.")
                continue
            if not end_date:
                end_date = start_date
            if end_date < start_date:
                warnings.append(
                    f"{sheet_name}: row {idx + 2} end date before start date for badge {badge}; dates swapped."
                )
                start_date, end_date = end_date, start_date

            requests.append(
                LeaveRequest(
                    badge=badge,
                    start_date=start_date,
                    end_date=end_date,
                    leave_type=leave_type,
                )
            )

        return requests

    def _parse_planner_sheet(self, warnings: list[str]) -> dict[str, dict[str, int]]:
        try:
            frame = pd.read_excel(self.workbook_path, sheet_name=self.planner_sheet)
        except ValueError:
            warnings.append(f"Planner sheet not found: {self.planner_sheet}")
            return {}

        if frame.empty:
            return {}

        columns = {_normalize_column_name(column): column for column in frame.columns}
        badge_col = _pick_column(columns, ["badge", "employee_badge", "emp_badge", "id", "employee_id"])
        regular_col = _pick_column(columns, ["regular_target", "regular", "target", "regular_shifts"])
        max_col = _pick_column(columns, ["max_target", "max", "max_shifts"])

        if not badge_col:
            warnings.append(
                f"{self.planner_sheet}: no badge column found; planner targets skipped."
            )
            return {}

        planner_lookup: dict[str, dict[str, int]] = {}
        for _, row in frame.iterrows():
            badge = str(row.get(badge_col) or "").strip()
            if not badge:
                continue

            regular_target = _to_int(row.get(regular_col)) if regular_col else None
            max_target = _to_int(row.get(max_col)) if max_col else None
            planner_lookup[badge] = {
                "regular_target": regular_target if regular_target is not None else 0,
                "max_target": max_target if max_target is not None else 0,
            }

        return planner_lookup


def _normalize_column_name(value: Any) -> str:
    return str(value or "").strip().lower().replace(" ", "_")


def _pick_column(columns: dict[str, str], candidates: list[str]) -> str | None:
    for candidate in candidates:
        if candidate in columns:
            return columns[candidate]
    return None


def _to_int(value: Any) -> int | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _to_date(value: Any) -> date | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)):
        try:
            excel_date = from_excel(value)
            return excel_date.date() if isinstance(excel_date, datetime) else excel_date
        except Exception:
            return None
    if isinstance(value, str) and value.strip():
        try:
            return date_parser.parse(value).date()
        except (ValueError, TypeError, OverflowError):
            return None
    return None


def expand_date_range(start_date: date, end_date: date) -> list[date]:
    current = start_date
    output: list[date] = []
    while current <= end_date:
        output.append(current)
        current += timedelta(days=1)
    return output
