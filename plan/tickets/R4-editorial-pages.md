# R4 — Editorial design: pages

## Status
Done — #64

The pages get restyled on the R3 foundation, following the spec in `R3-editorial-design.md`. Reference artboards: "F ·
Editorial" (Log) and "G · Editorial — Recipes" on https://claude.ai/artifact/VADNBeFaJgDqS1cscfNwSF. No charts.

## Scope
- Log (`LogPage`, `TodayLogPage`, `web/src/log/`):
  - Header: the eyebrow "Food log · <weekday>", the serif date as title, and "← Previous / Today / Next →" as text
    buttons on the right.
  - Day total: a row of four columns split by `rule` lines (Energy, Protein, Carbs, Fat). Big serif figures, a
    `muted` unit, and "Incomplete" in `accent`.
  - Meals: a two-column grid with a 48px gap. Each meal has a serif heading with its kcal on the right, rows split by
    `rule-soft`, and a "+ Add to <meal>" button in `accent`.
- Recipe book (`RecipesPage`):
  - Header: the eyebrow "The household cookbook · <count> recipes", the title "Recipes", and a primary "New recipe"
    button.
  - Search and filter: an underlined search field with an italic serif placeholder, and the "Incomplete only"
    checkbox beside it.
  - The list reads like a cookbook index, in two columns (`columns: 2 380px`):
    - It is grouped by first letter, each group under a big italic serif letter in `accent`.
    - Each entry is a serif name, then "Incomplete" in `accent` on the right when that applies, with a dotted
      leader running between them.
  - Servings, ingredient count and kcal per serving are left out until the recipe summary API returns them.
- Recipe, food, settings, household, auth and invite pages: the page header pattern, sections in place of cards, and
  forms using the restyled fields.
- New i18n keys in `en` and `es-AR`.

## Acceptance criteria
- Each restyled page matches its reference artboard where one exists, and otherwise follows the R3 spec.
- Each page still works at 390px wide: the meal grid and the recipe index fall back to one column.
- The tests of the changed pages and components pass.
- `make lint test` passes.

## Handoff notes
- Every page uses `PageHeader` and ruled `Card` sections; `Card`'s title is an `h2`. The recipe book is `RecipeIndex`.
- Decisions: "+ Add to <meal>" reveals the add form (hidden before); meals show only kcal; the foods search button stays for touch users.
- Below 640px the day's figures drop to 40px in two columns.
