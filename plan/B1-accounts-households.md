# B1 — Accounts and households

## Scope
- allauth headless: sign-up with email verification, login, logout, password reset; SPA pages for each.
  Emails translated (`en`, `es`) in the recipient's language. Email via `EMAIL_URL` (SES on AWS, SMTP homelab).
- Sign-up creates a Household; user is owner. Owner invites members by email; invitee joins the household.
- User settings: language (persisted server-side, applied to SPA and emails).
- Household settings: name, time zone, plan start weekday (default Sunday), plan length in days (default 7),
  meal types planned (default lunch + dinner), people count (default = members).
- `for_household` manager, request household resolution, isolation test helper.
- `accounts.public`: `get_household(id)`, `get_household_settings(id)`, `list_members(id)` returning DTOs.
- Sign-up rate limit.

## Acceptance criteria
- A visitor signs up, verifies email, lands on an empty dashboard showing the household name.
- Owner invites a second email; that user accepts and sees the same household.
- A user of household A gets 404 on any endpoint of household B (test).
- A user with language `es-AR` receives the invite/verification email in Spanish.
- Settings changes persist across reloads.

## Handoff notes
