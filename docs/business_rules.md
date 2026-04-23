# Business Rules (Phase 1)

## Workbook assumptions

- Row 2: assignment codes
- Row 3: day names
- Row 4: dates
- Row 5+: staff rows
- Column A: staff name
- Column B: badge
- Cell B3: DAY or NIGHT mode

## Leave rules

- Vacation (`VACATION`) marks schedule as `VAC`
- Off request (`OFF`) marks schedule as `OFF`
- Locked/manual entries are protected from overwrite

## Weekend logic

- DAY mode weekend: Friday + Saturday
- NIGHT mode weekend: Thursday + Friday
