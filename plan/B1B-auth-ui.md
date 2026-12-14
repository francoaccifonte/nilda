# B1B — Auth UI

## Scope
- SPA routing; sign-up, login and logout; empty dashboard.
- Design system components: button, card.

## Acceptance criteria
- A new visitor signs up with email + password, lands on an empty dashboard showing their household name.

## Handoff notes
- Router: `react-router`; `BrowserRouter` + `AuthProvider` in `main.tsx`, routes in `App.tsx`.
- Session: `useAuth()` (`web/src/auth/context.ts`) → `{ me, setMe, loading }`; wrap anonymous-only pages in `RequireAnon`.
- API: `apiFetch` (`web/src/api/client.ts`) adds the CSRF header; returns `{ status, data }`.
- Design system: `Button`, `Card` (title is the page `h1`), `TextField`. Header actions go in `BaseLayout`'s `actions`.
