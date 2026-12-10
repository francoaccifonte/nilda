# B6 — Plan generation, shuffle, swap

## Scope
- Pure domain generator `apps/planning/domain/generator.py`: input = slots, candidate recipes with preferences
  (from `catalog.public`), last-eaten dates (from `journal.public`), rules; output = assignment of batches.
  Seeded RNG; seed stored on the plan.
- Rules (household settings): only `in_rotation` complete recipes; weight by rating/favorite; no repeat within
  N days (default 7, batches count once); max prep minutes per meal type/weekday; allowed tags per meal type;
  **leftover pattern**: which slots are cooked extra for which (default: dinner → next day lunch) and only for
  `keeps_as_leftover` recipes; soft fit to member targets (active once B9 exists).
- Generate fills empty unlocked slots; Shuffle re-rolls unlocked slots with a new seed; lock/unlock;
  Swap on one slot lists 5 best alternatives + one random. Batches move as a unit; locking any slot of a batch
  locks the batch.
- Unsatisfiable slots stay empty with a translated reason.

## Acceptance criteria
- 10 in-rotation recipes, 7-day lunch+dinner plan, default leftover pattern ⇒ 7 cook dinners, 6 leftover lunches
  (Monday–Saturday) + Sunday lunch cooked, no recipe repeated inside 7 days.
- A recipe with `keeps_as_leftover = false` is never assigned to a dinner whose next lunch is a leftover slot.
- Locked batches are unchanged after Shuffle; swapping a cook slot also changes its leftover slot.
- Same seed + inputs ⇒ same plan; favorites appear more often across many seeds (property test).
- 3 recipes with a 7-day no-repeat rule ⇒ remaining slots empty with reason "not enough recipes".
- Generator tests run without a database.

## Handoff notes
