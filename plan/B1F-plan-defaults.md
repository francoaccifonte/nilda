# B1F — Plan defaults

## Scope
- Household plan defaults: start weekday (default Sunday), length in days (default 7, 1–31), meal types planned
  (default lunch + dinner, at least one). Edited by any member in its own section of `/settings/`.
- `accounts.public.plan_defaults`: the defaults as a DTO.

## Contract (B1E is built in parallel)
- `GET|PATCH /api/v1/households/{id}/plan-defaults`: `start_weekday` (0 = Monday … 6 = Sunday), `length_days`, `meal_types`.
- UI: `web/src/household/PlanDefaultsForm.tsx`, API calls in `web/src/api/planDefaults.ts`.

## Acceptance criteria
- Changes persist and are shown on reload.

## Handoff notes
