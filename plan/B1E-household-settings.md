# B1E — Household name and time zone

## Scope
- Household name and time zone (default `America/Argentina/Buenos_Aires`), edited by any member in a section of `/settings/`
  for the active household.
- `accounts.public`: `HouseholdDTO` carries `time_zone`.

## Contract (B1F is built in parallel)
- `GET /api/v1/households/{id}` also returns `time_zone`; `PATCH` on the same path takes `name`, `time_zone`.
- `GET /api/v1/time-zones`: the accepted IANA names.
- UI: `web/src/household/HouseholdForm.tsx`, API calls in `web/src/api/households.ts`.

## Acceptance criteria
- A name or time zone change persists and is shown on reload.

## Handoff notes
- `Household.time_zone` (migration `accounts/0005`); `HouseholdDTO.time_zone` is required.
- Accepted names and default: `accounts.domain.time_zones`, read from the server's tz database (the image ships
  Debian's, without the legacy aliases, e.g. `America/Buenos_Aires`).
- `PATCH /api/v1/households/{id}`: both fields optional; unknown time zone or blank name → 422.
- UI: `HouseholdForm` sits in the settings card when there is an active household, with its own save button.
- Shared components added: `SelectField`, `FormSection`.
