# B1D — Settings

## Scope
- Django gettext (`LocaleMiddleware`, `locale/`, `compilemessages`).
- User setting: language, stored in the backend and the single source of truth when logged in (anonymous pages use `navigator.language`, default `en`). The switch lives in `/settings/`: saving PATCHes the setting and reloads the page; replaces the B0F home page switch.
- Household settings: name, time zone (default to argentina), plan start weekday (default Sunday), plan length in days (default 7),
  meal types planned (default lunch + dinner), people count (default = members).
- `accounts.public`: settings as DTOs.

## Acceptance criteria
- Settings changes persist and are shown on reload.

## Handoff notes
