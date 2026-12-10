# B12 — Scheduled weekly planning

## Scope
- Scheduler runs `manage.py run_planning` hourly; idempotent per household and period.
- On the plan weekday at the configured time (default 09:00 local), create a draft plan for the next period with
  Generate applied (leftover pattern included) and build its grocery list.
- Email members (in each member's language) with plan summary and links to plan and grocery list; opt-out per user.
- "Activate" on a draft makes it the active plan.
- Job runs logged with counts; failures trigger the existing alarm on AWS.

## Acceptance criteria
- Plan weekday Sunday: a run on Sunday 09:xx creates exactly one draft plan, even if run twice.
- Changing the weekday to Saturday moves the next run.
- Members receive the email in their language (SMTP backend in tests, real send on AWS).

## Handoff notes
