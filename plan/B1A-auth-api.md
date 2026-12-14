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
- Endpoints under `/api/v1/`: `GET auth/csrf`, `POST auth/signup|login|logout`, `GET auth/me`, `GET households/{id}`. No docs UI.
- Unsafe requests need `X-CSRFToken` from the `csrftoken` cookie; call `auth/csrf` first. Login rotates the token.
- A new Ninja router: add it in `nilda/api.py`, expose `http.router` in `tach.toml`. Anonymous unsafe endpoints need `@csrf_checked` (`apps/accounts/http.py`).
- `User` is `AbstractBaseUser` with `email` as login; no permissions or admin.
- Household-owned models: `objects = HouseholdQuerySet.as_manager()` (`apps.accounts.public.tenancy`), read with `.for_household(request.household)`. Type requests as `HouseholdRequest`.
- `accounts.public`: `dtos`, `households.household_of` / `members`, `tenancy`.
- Isolation tests: `member_client` and `assert_isolated` fixtures in `apps.accounts.public.testing`, registered by the root `conftest.py`.
- `make run` migrates first. `deploy/compose.yml` still doesn't run migrations; the homelab `migrate` service does.
