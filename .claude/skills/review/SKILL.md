---
name: review
description: Review a nilda pull request, or the current branch, against the repo's standards and patterns.
disable-model-invocation: true
argument-hint: "[PR number]"
---

Review whether the change follows nilda's standards and patterns. Correctness bugs are out of scope (`/code-review`
covers them), and so is anything a linter or git hook already enforces.

## 1. Load the change

- With a PR number (`$ARGUMENTS`): `gh pr view <n>` and `gh pr diff <n>`.
- Without one: `git diff master...HEAD` and `git log master..HEAD`.
- Find the ticket it implements (`plan/B*.md` or `plan/tickets/R*.md`, named by the branch or the PR body) and read
  it. Its scope is the yardstick for the "lean" and "scoped diff" checks.

## 2. Check the size

Count changed lines, excluding `uv.lock`, `web/pnpm-lock.yaml`, `*/migrations/*`, `db/schema.sql` and generated files.
Over about 1,000 lines: stop before reviewing. Say the PR is too big for one reviewer and propose splitting the review
by area (one agent per `apps/<app>`, one for `web/`, one for the rest). Wait for the user's go-ahead before starting
them. Otherwise review in a single pass, with no subagents.

## 3. Review

Read changed files whole when placement or layering depends on context. Check each point:

**Backend layering.** Each layer holds only its own job:
- `views/*.py`: HTTP only. Route, auth, unpacking the schema, `render_use_case(...)` and the status code. Any
  business logic, query or branching on domain state in a view is a finding.
- `views/schemas/`: request and response shapes only.
- `use_cases/`: the business logic, one `UseCase` per file. Input checks go in `validate()`, never in `_perform()`.
  Effects go in `_perform()`. No `services.py` or similar modules that grow without bound.
- `domain/`: pure logic, with no ORM and no HTTP.
- `models/`: persistence only, one model per file.

**Be mindful of where code lives.** This is the point most often gotten wrong, so give it the most care. For every
new file, and every function moved or added, ask whether this is where a reader would look for it:
- It belongs to the app that owns its data or behaviour, not to the project root, `nilda/` or another app. Another
  app reaches it only through that app's `public/`.
- `shared/` is only for code that several apps actually use today, not for code that might be reused someday.
- Group by cohesion: code that acts on the same table, or shares a validation, a serializer or a path, sits together.
  Several endpoints in one file are fine when they share those things. Never ask for a split just to satisfy a
  one-unit-per-file reading of the rules.
- No catch-all names (`utils`, `helpers`, `common`, `misc`, `services`). A file is named after its one
  responsibility, and a file that has gained a second responsibility should be split.
- Tests sit next to the tests of the unit they exercise, under the same app and layer.
- Frontend: pages make no fetch calls; requests go through the resource's client in `web/src/api/`. UI used in more
  than one place lives in `web/src/components/`, not copied into a feature folder.

**Lean.** Flag features, options, guards, configuration and abstractions that the ticket didn't ask for. Flag code
far larger than what it does.

**Scoped diff.** Every hunk must trace back to the ticket. Flag drive-by renames, rewording, reformatting, reordering,
changed routes, fields or units, and files rewritten whole when an edit would do.

**Integrity validations only.** Flag a constraint on user input only when it limits what users may record (how many
entries, which combinations) and the data would still be well-formed without it. Validations that keep data
well-formed are fine even when they look like business rules: ownership, existence, finite numbers, enums, value
ranges that fit the column. When unsure, raise it as a question, not a finding.

**Names.** A name says what the thing holds (`hashed_password`, not `password`, for a hash), including its unit where
it has one.

**UI robustness.** Buttons that send a request are disabled until the server replies. Numeric inputs reject values the
backend can't store (non-finite, overflowing). Every failed request shows an error; none fails silently.

**Errors in English only.** Error messages show the API's `detail` or an English constant, with no locale keys. Every
other UI string exists in both `en` and `es-AR`.

**No documenting around problems.** Flag new comments, README caveats or "known limitation" notes that describe a
problem instead of fixing it. Tech debt that is out of scope goes in a `plan/tickets/R<n>-<slug>.md` ticket, never in
a TODO comment or a GitHub issue.

## 4. Report

List findings in chat, most important first, one per item:

`file:line` · rule · what is wrong · the fix

Put open questions (such as unsure integrity cases) in a separate list after the findings. With no findings, say so in
one line. Change nothing unless the user asks. When asked to fix, commit the fixes onto the PR's branch and push.
