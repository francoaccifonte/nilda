# B1D — User language

## Scope
- User setting: language, stored in the backend and the single source of truth when logged in (anonymous pages use `navigator.language`, default `en`). The switch lives in `/settings/`: saving PATCHes the setting and reloads the page; replaces the B0F home page switch.

## Acceptance criteria
- A language change persists and is shown on reload.

## Handoff notes
- `User.language` (`en` | `es-AR`); `GET|PATCH /api/v1/auth/me` carry it, sign-up takes it.
- SPA: `AuthProvider` applies `me.language`, else `detectLanguage(navigator.languages)` (`web/src/i18n`).
- `/settings/` = `pages/SettingsPage.tsx` behind `RequireAuth`; B1E adds its section there.
- `LanguageSwitch` is controlled (`value`, `onChange`).
