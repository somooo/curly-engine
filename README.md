# RT Schedule Automation Desktop App

Offline Python application to replace the existing Excel/VBA monthly scheduling process.

## Current status

Phase 1 implemented (core import + validation pipeline, no GUI yet):

- Workbook import for schedule / vacation / off request / planner sheets
- Data models (`Staff`, `LeaveRequest`, `ScheduleState`)
- Regular target and max target calculation
- Vacation and off request application with locked-cell protection
- Validation checks and CLI summary output

## Input workbook expectations

- Schedule sheet
  - Row 2: assignment codes
  - Row 3: day names
  - Row 4: dates
  - Row 5 onward: staff rows
  - Column A: name
  - Column B: badge
  - Cell B3: mode (`DAY` or `NIGHT`)
- Vacation sheet
- Off Request sheet
- v_planner sheet

## Basic workflow

1. Load workbook
2. Parse schedule + leave + planner sheets
3. Calculate regular/max targets
4. Apply vacations and off requests
5. Validate schedule
6. Review CLI warnings and summary

## Run locally

### Windows 11 (PowerShell)

```powershell
py -3 -m pip install -r requirements.txt
py -3 main.py C:\path\to\workbook.xlsx
```

### macOS / Linux

```bash
python3 -m pip install -r requirements.txt
python3 main.py /path/to/workbook.xlsx
```

## Quick laptop test (one command)

If you want a ready-made workbook to verify everything quickly:

```powershell
py -3 quick_test.py
```

```bash
python3 quick_test.py
```

This will:
- generate `data/sample_input/phase1_sample.xlsx`
- run the Phase 1 CLI (`main.py`) against it
- print summary and validation output in your terminal

## Future extensions

- Deterministic automation engine (Phase 2)
- Excel export sheets for summary and warnings (Phase 3)
- PySide6 desktop UI (Phase 4)
