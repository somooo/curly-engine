# Workflow

## CLI usage

Windows (PowerShell):

```powershell
py -m pip install -r requirements.txt
py main.py .\path\to\workbook.xlsx
```

macOS / Linux:

```bash
python3 -m pip install -r requirements.txt
python3 main.py /path/to/workbook.xlsx
```

Optional sheet remapping:

Windows (PowerShell):

```powershell
py main.py workbook.xlsx --schedule-sheet MySchedule --vacation-sheet Vacations --off-sheet OffRequests --planner-sheet v_planner
```

macOS / Linux:

```bash
python3 main.py workbook.xlsx \
  --schedule-sheet MySchedule \
  --vacation-sheet Vacations \
  --off-sheet OffRequests \
  --planner-sheet v_planner
```

## Output

- Parsing summary (mode, dates, staff, codes)
- Per-staff target summary
- Warnings and validation messages
