# B6 — Plan generation, shuffle, swap

## Scope
- `catalog.Recipe` gains the fields B4A deferred: prep minutes, tags, rating, favorite, in_rotation; the recipe
  form edits them.
- Pure domain generator `apps/planning/domain/generator.py`: inputs = empty slots in a date range, candidate recipes with
  preference (rating, favorite), last-cooked dates, constraints; output = assignment. Seeded RNG; each Generate/Shuffle
  stores a `GenerationRun(household, from, to, seed)`.
- `PlannedMeal.origin` (`manual|generated`): generated rows get `generated`; editing a row by hand makes it `manual`.
- Rules (household-editable in settings): only `in_rotation` recipes that are not incomplete; weight by rating/favorite;
  no recipe repeated within N days (default 7) including recent history; optional max prep minutes per
  weekday meal type; recipe tags allowed per meal type; soft preference for plans close to member targets (once B9 exists, no-op before).
- Leftover pattern (household setting, default dinner → next-day lunch): generator fills leftover meals from
  cook meals; Shuffle and Swap move a cook slot together with its leftovers.
- On `/plan/`, for the range shown: "Generate" fills empty slots; "Shuffle" re-rolls `generated` meals (new seed);
  "Swap" on one meal shows 5 best alternatives and a random one. `manual` meals are never touched.
- When constraints cannot be satisfied, the slot stays empty with the reason shown.

## Acceptance criteria
- With 10 in-rotation recipes, Generate fills a 7-day lunch+dinner range with no repeat inside 7 days.
- With the default leftover pattern, each Monday–Saturday lunch is leftovers of the previous dinner.
- Manual meals (e.g. a pre-entered pizza) are unchanged after Generate and Shuffle.
- Same seed + same inputs ⇒ same plan (unit test).
- Favorites appear statistically more often (property test over many seeds).
- With 3 recipes and a 7-day no-repeat rule, remaining slots are empty with reason "not enough recipes".
- Generator unit tests run without a database.

## Handoff notes
