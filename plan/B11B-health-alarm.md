# B11B — Health alarm

## Scope
- CloudWatch alarm on failed health check (`/healthz`), notifying by email.

## Acceptance criteria
- Health alarm exists (visible in `terraform state list`).
- Stopping the app on AWS fires the alarm; starting it again clears it.

## Handoff notes
