# R7 — Edit a custom food's unit

## Status
Not started

## Scope
- A custom food's form (new and edit) takes an optional unit: a label ("unidad", "feta") and what one weighs in
  grams. Both set or both blank; grams finite and > 0.
- `FoodIn` gains `portion: {description, grams} | null`. Creating or updating a custom food creates, renames or
  reweighs its one `Portion`; blank deletes it, and lines logged in it move to grams as in R5's migration.
- Curated foods stay read-only: their unit is shown, not edited.

## Acceptance criteria
- Creating "Medialuna" with "unidad" = 45 g offers g, kg and "unidad" in the log.
- Changing it to 50 g updates the food page; clearing it leaves g and kg.
- Unit tests: create/update with, without and clearing the unit; half-filled unit is a 422.

## Handoff notes
