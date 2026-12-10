# B13 — Portfolio demo and es-AR

## Scope
- Spanish (es-AR) translation of all UI strings; language picker per user; English default.
- Demo household seeded with Argentine recipes and a month of logs; "Try the demo" logs in as a read-write demo
  user; demo data reset nightly by the scheduler (AWS only).
- Landing page explaining the product; root `README.md` with architecture diagram, screenshots, how to run
  locally, deploy to homelab and AWS.

## Acceptance criteria
- Every page renders fully in es-AR (test fails on untranslated strings in templates).
- Visitor clicks "Try the demo" and sees populated plan, grocery list, reports and calendar.
- Changes made by a demo visitor are gone after the nightly reset.
- A new clone following the README reaches a running local app with one command.

## Handoff notes
