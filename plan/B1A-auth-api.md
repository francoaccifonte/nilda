# B1A — Auth API

## Scope
- Ninja JSON API at `/api/v1/`.
- Django auth: sign-up with email + password (no verification), login, logout, current user. No password reset; an admin resets it with `manage.py changepassword`.
- Sign-up creates a Household; user is its owner.
- `for_household` manager + middleware setting `request.household`; base test helper asserting isolation.
- `accounts.public`: household and members as DTOs.

## Acceptance criteria
- Sign-up through the API creates a household with the user as owner and logs them in.
- Login, logout and current user work through the API.
- A user from household A gets 404 on any URL of household B (test covers it).

## Handoff notes
