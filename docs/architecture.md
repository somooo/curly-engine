# Architecture

## Phase 1 scope

- Parse workbook data into `ScheduleState`
- Parse leave sheets into `LeaveRequest` entries
- Parse planner targets and apply defaults
- Apply vacations and off requests while protecting locked entries
- Validate key constraints and print warnings in CLI

## Runtime flow

1. `ExcelImporter.load()`
2. `PlannerService.calculate_regular_targets()`
3. `VacationService.apply_vacations()`
4. `OffRequestService.apply_off_requests()`
5. `ValidationService.validate()`
6. CLI prints summary and warnings
