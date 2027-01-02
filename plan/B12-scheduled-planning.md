# B12 — Scheduled weekly planning

## Scope
- Scheduler service (`supercronic` sidecar) in `deploy/compose.yml`.
- Scheduler crontab runs `manage.py run_planning` hourly; idempotent per household and window.
- On the household's `start_weekday` (time configurable, default 09:00 local), run the B6 generator over the current
  window's empty slots (window from B5A's domain function) and build that window's grocery list.
- The B5A dashboard card stays the manual entry point; there are no drafts and no activation.
- Job runs logged with counts.

## Acceptance criteria
- With start weekday = Sunday, a run on Sunday 09:xx generates the window once, even if run twice.
- Manual meals already in the window are unchanged.
- Changing the start weekday to Saturday moves the next run.

## Handoff notes
