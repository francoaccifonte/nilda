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
- `accounts.public`: `plan_defaults.plan_defaults(household)` → `PlanDefaultsDTO`; `meal_types.MealType`.
- No `accounts.PlanDefaults` row means the standard defaults (`accounts/domain/plan_defaults.py`).
- `PATCH` takes all three fields; `meal_types` come back once each, in the order of the day.
- SPA: `household/PlanDefaultsForm`, a tab of `/settings/`. Settings tabs use `settings/useDraft` and
  `components/SettingsForm`; unsaved changes lock the other tabs.
- New components: `SelectField`, `CheckboxGroup`.
