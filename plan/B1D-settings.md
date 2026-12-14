# B1D — User language

## Scope
- User setting: language, stored in the backend and the single source of truth when logged in (anonymous pages use `navigator.language`, default `en`). The switch lives in `/settings/`: saving PATCHes the setting and reloads the page; replaces the B0F home page switch.

## Acceptance criteria
- A language change persists and is shown on reload.

## Handoff notes
