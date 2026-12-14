# B1 — Accounts and households

## Scope
- Ninja JSON API at `/api/v1/`.
- Design system components: button, card.
- Django auth: sign-up with email + password (no verification), login, logout. No password reset; an admin resets it with `manage.py changepassword`. Django gettext (`LocaleMiddleware`, `locale/`, `compilemessages`).
- Sign-up creates a Household; user is its owner. Owner creates an invite link and shares it by hand; whoever opens it signs up or logs in and joins the household.
- User setting: language, stored in the backend and the single source of truth when logged in (anonymous pages use `navigator.language`, default `en`). The switch lives in `/settings/`: saving PATCHes the setting and reloads the page; replaces the B0F home page switch.
- Household settings: name, time zone, plan start weekday (default Sunday), plan length in days (default 7),
  meal types planned (default lunch + dinner), people count (default = members).
- `for_household` manager + middleware setting `request.household`; base test helper asserting isolation.
- `accounts.public`: household, settings and members as DTOs.
- Sign-up rate limit (public demo exposure).

## Acceptance criteria
- A new visitor signs up with email + password, lands on an empty dashboard showing their household name.
- Owner creates an invite link; a second user opens it, signs up and sees the same household.
- A user from household A gets 404 on any URL of household B (test covers it).
- Settings changes persist and are shown on reload.

## Handoff notes
