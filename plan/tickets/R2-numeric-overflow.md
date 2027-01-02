# R2 — Numeric overflow in computed values

## Status
Not started — inputs are checked to be finite; computed values (line macros, day totals) aren't

## Scope
- Inputs are checked to be finite, but values computed from them aren't. A float holds at most ~1.8e308; past that
  they become `inf`, the API answers `Infinity` in JSON, the browser can't parse it, and every request for that data
  fails.
- Log (B3): `amount` and its grams are checked to be finite, so `1e306 kg` is rejected. Still open:
  - A line's macros (`kcal_per_100g × grams / 100`, `apps/journal/domain/macros.py`) can overflow: `1e305 kg` of a
    900 kcal/100 g food has finite grams but infinite kcal.
  - The day's totals sum its lines, so lines that each fit can overflow together.
  - Custom food nutrients are only checked to be finite, so the grams that fit depend on the food.
- Other places that compute from user numbers (recipes, plans, reports, grocery lists) likely need the same fix:
  decide the approach once they exist, for all of them.
- Options:
  - Reject a change when anything computed from it wouldn't be finite (line macros, day totals). No arbitrary limit.
  - Fixed upper limits on inputs (grams per line, nutrients per 100 g), chosen so totals can't overflow.
- Note: number inputs (`type="number"`, e.g. `web/src/log/QuantityFields.tsx`) accept scientific notation (`1e306`),
  and the API takes any JSON number. The notation isn't the cause (307 typed digits or a direct API call do the same),
  but it makes the problem much easier to surface.

## Acceptance criteria
- No input accepted by the API makes a response contain `Infinity` or `NaN`.
- A rejected change answers 422 with an English error and leaves stored data unchanged.
- Unit tests for each place that computes from user numbers, including a value just over the limit.

## Handoff notes
