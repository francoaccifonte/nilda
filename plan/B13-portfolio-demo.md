# B13 — Portfolio demo

## Scope
- Demo household seeded with recipes (English and Spanish names), a month of logs and an active plan with leftovers;
  "Try the demo" logs in as a demo user; demo data reset nightly by the scheduler (AWS only).
- Landing page (both languages) explaining the product.
- Root `README.md`: architecture diagram (apps, boundaries, deploy), screenshots, run locally, deploy to homelab and AWS.

## Acceptance criteria
- "Try the demo" shows a populated plan, grocery list, reports and calendar in English by default.
- Demo visitor changes are gone after the nightly reset.
- A new clone following the README reaches a running local app with one command.

## Handoff notes
