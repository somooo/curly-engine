"""Create a sample workbook and run the Phase 1 pipeline.

Usage:
    python quick_test.py
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook


def build_sample_workbook(output_path: Path) -> Path:
    """Build a workbook that matches the expected Phase 1 input format."""
    wb = Workbook()

    schedule = wb.active
    schedule.title = "Schedule"

    # Core metadata and headers.
    schedule["B3"] = "DAY"
    schedule["A2"] = "Name"
    schedule["B2"] = "Badge"
    schedule["A3"] = "Day Name"
    schedule["A4"] = "Date"

    start_date = date(2026, 5, 1)
    codes = ["ER", "ICU", "WARD", "ER", "ICU", "WARD", "ER"]

    for offset, code in enumerate(codes):
        col = 3 + offset  # C onward
        work_date = start_date + timedelta(days=offset)
        schedule.cell(row=2, column=col, value=code)
        schedule.cell(row=3, column=col, value=work_date.strftime("%A"))
        schedule.cell(row=4, column=col, value=work_date)

    # Staff rows (row 5 onward): name in A, badge in B.
    staff_rows = [
        ("Alice DIP", "1001"),
        ("Bob SCDP", "1002"),
        ("Carol SANG", "1003"),
        ("Derek", "1004"),
    ]
    for row_idx, (name, badge) in enumerate(staff_rows, start=5):
        schedule.cell(row=row_idx, column=1, value=name)
        schedule.cell(row=row_idx, column=2, value=badge)

    # Manual/locked entries to prove protected behavior.
    schedule.cell(row=5, column=3, value="ER")
    schedule.cell(row=6, column=4, value="ICU")

    vacation = wb.create_sheet("Vacation")
    vacation.append(["badge", "start_date", "end_date"])
    vacation.append(["1003", date(2026, 5, 2), date(2026, 5, 3)])
    vacation.append(["1004", date(2026, 5, 6), date(2026, 5, 6)])

    off_request = wb.create_sheet("Off Request")
    off_request.append(["badge", "start_date", "end_date"])
    off_request.append(["1002", date(2026, 5, 4), date(2026, 5, 5)])
    off_request.append(["1001", date(2026, 5, 7), date(2026, 5, 7)])

    planner = wb.create_sheet("v_planner")
    planner.append(["badge", "regular_target", "max_target"])
    planner.append(["1001", 5, 7])
    planner.append(["1002", 5, 7])
    planner.append(["1003", 4, 6])
    planner.append(["1004", 4, 6])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    return output_path


def run_phase1_cli(workbook_path: Path) -> int:
    """Run the current CLI so laptop users can test with one command."""
    script_path = Path(__file__).resolve().parent / "main.py"
    cmd = [sys.executable, str(script_path), str(workbook_path)]
    print("Running:", " ".join(cmd), flush=True)
    print("-" * 80, flush=True)
    completed = subprocess.run(cmd, check=False)
    print("-" * 80, flush=True)
    return completed.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Quick local Phase 1 test runner")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/sample_input/phase1_sample.xlsx"),
        help="Where to save the generated sample workbook.",
    )
    args = parser.parse_args()

    workbook = build_sample_workbook(args.output)
    print(f"Sample workbook created at: {workbook.resolve()}", flush=True)
    return run_phase1_cli(workbook)


if __name__ == "__main__":
    raise SystemExit(main())
