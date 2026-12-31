---
name: verify
description: Run nilda and drive it in a real browser to observe a change, saving screenshots the user can find. Use when asked to verify, test in the browser, screenshot, or check a branch or PR works in the real app.
---

1. Start the app in the background: `make run PORT=8765` (builds the SPA, migrates, serves; each worktree has its own
   database). In a fresh worktree run `make setup` first. Wait for `curl -sf localhost:8765/healthz`.
2. Write a script per flow, named after what it checks (its run folder takes the name), in `$CLAUDE_JOB_DIR/tmp` (or a `mktemp -d`) and run it with
   `PYTHONPATH=<worktree> uv run python <script>`:

   ```python
   from devtools.browse import browse

   with browse() as run:  # Chromium, signed up as a fresh user with its own household
       run.page.goto(run.url("/log/"))
       run.shot("empty-day")  # saves NN-empty-day.png and prints its path
       # JSON API under /api/v1, CSRF header included
       run.api("POST", "/households/1/invites")
       other = run.other_user()  # second, signed-out user; call other.sign_up() if needed
   ```

   `browse(sign_up=False)` starts signed out. `run.page` is a Playwright `Page`.
3. Take a screenshot at each step the change affects, named after what it shows. Read each one back before claiming
   the step works.
4. Report every step checked with its screenshot's absolute path, and each trace's absolute path (`<script>.trace.zip`,
   `<script>-other.trace.zip` for the second user). Each `browse()` writes into its own run folder,
   `<main checkout>/.screenshots/<branch>/<YYYY-MM-DD>-<NNN>-<script>/`, the same from every worktree; earlier runs
   are kept. A trace opens with `uv run playwright show-trace <path>`, or pick one from a menu with `make replay`.
5. Stop the server you started.

Routes: `/accounts/signup/`, `/accounts/login/`, `/log/`, `/log/<YYYY-MM-DD>/`, `/foods/`, `/foods/new/`,
`/settings/`, `/households/`, `/accounts/invite/<token>/`. The current user is `GET /api/v1/auth/me`.
