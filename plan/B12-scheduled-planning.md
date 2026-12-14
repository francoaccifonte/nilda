# B12 — Scheduled weekly planning

## Scope
- Scheduler service (`supercronic` sidecar) in `deploy/compose.yml`.
- Scheduler crontab runs `manage.py run_planning` hourly; idempotent per household and period.
- On the household's plan weekday (time configurable, default 09:00 local), auto-create a draft plan for the
  next period with Generate applied, and build its grocery list.
- "Activate" on a draft plan makes it the active plan.
- Job runs logged with counts.

## Acceptance criteria
- With plan weekday = Sunday, a run on Sunday 09:xx creates exactly one draft plan, even if run twice.
- Changing the plan weekday to Saturday moves the next run.

## Handoff notes
