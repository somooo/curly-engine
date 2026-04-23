# Workflow

## CLI usage

```bash
pip install -r requirements.txt
python main.py /path/to/workbook.xlsx
```

Optional sheet remapping:

```bash
python main.py workbook.xlsx \
  --schedule-sheet MySchedule \
  --vacation-sheet Vacations \
  --off-sheet OffRequests \
  --planner-sheet v_planner
```

## Output

- Parsing summary (mode, dates, staff, codes)
- Per-staff target summary
- Warnings and validation messages
