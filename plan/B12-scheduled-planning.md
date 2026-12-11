# B12 — Scheduled weekly planning

## Scope
- Scheduler service (`supercronic` sidecar) in `deploy/compose.yml`.
- Scheduler crontab runs `manage.py run_planning` hourly; idempotent per household and period.
- On the household's plan weekday (time configurable, default 09:00 local), auto-create a draft plan for the
  next period with Generate applied, and build its grocery list.
- Email to household members (in each member's language) with plan summary and links (plan, grocery list); opt-out per user.
- "Activate" on a draft plan makes it the active plan.
- Job runs logged with counts; failures raise the existing CloudWatch alarm on AWS.

## Acceptance criteria
- With plan weekday = Sunday, a run on Sunday 09:xx creates exactly one draft plan, even if run twice.
- Changing the plan weekday to Saturday moves the next run.
- Members receive the email (verified via the SMTP backend in tests and a real send on AWS).

## Handoff notes
