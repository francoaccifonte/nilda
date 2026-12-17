---
name: verify
description: Run nilda and drive it in a real browser to observe a change.
---

- Start (background): `make run PORT=8765` (builds the SPA, migrates, serves; each worktree has its own database).
  Port 8000 may be in use. In a fresh worktree run `make setup` first.
- Drive: `uv run --no-project --with playwright python -I <script>` from a `mktemp -d`, launching with
  `executable_path="/usr/bin/chromium"`.
- New user: `/accounts/signup/` (email, password fields, household name). Settings are at `/settings/`.
- API probes: reuse the browser context's `csrftoken` cookie as `X-CSRFToken`, with a `Referer` header.
- Second household member: `POST /api/v1/households/{id}/invites`, then `POST /invites/{token}/accept` and
  `POST /households/{id}/select` as the other user.
