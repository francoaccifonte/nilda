# B2B — Custom foods

## Scope
- Create and edit a custom food (from a package label): name and the README nutrients, all optional; one
  "values are per ___ g" field (default 100), stored converted to per 100 g.
- Custom foods belong to the active household (`household_id`, `source=custom`); any member can edit them.
  Curated foods are read-only. No delete.
- Custom foods appear in `/foods/` search and detail for their household only.

## Acceptance criteria
- A custom food entered as "per 30 g" with 120 kcal displays 400 kcal per 100 g.
- A food saved with only a name is accepted and shows its nutrients as unknown.
- Another household neither finds nor edits it (cross-household isolation test); curated foods reject edits.

## Handoff notes
