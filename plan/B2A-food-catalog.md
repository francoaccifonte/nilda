# B2A — Food catalog (curated USDA foods)

## Scope
- `catalog` app. `Food`: name, `source` (`usda` | `custom`), `usda_id`, nutrients per 100 g per README contract
  (all nullable = unknown), `household_id` null for curated foods.
- Curated seed: ~300–400 everyday ingredients in a repo file, one per USDA SR Legacy food (`usda_id`, Spanish name
  as used in Argentina, nutrients copied from USDA). No USDA import or USDA calls at runtime.
- `manage.py load_foods`: upserts the seed by `usda_id` (adds new foods, updates names and nutrients); runs on every
  deploy after `migrate`.
- Food names are Spanish only, in every UI language; no aliases or translations.
- Search page `/foods/`: case- and accent-insensitive match of every typed word on the name.
- Food detail: nutrients per 100 g; unknown values shown as "—".

## Acceptance criteria
- Searching "pechuga" or "pollo pechuga" returns "Pechuga de pollo, cruda"; "pure" returns "Puré de tomate".
- Re-running `load_foods` does not duplicate foods and applies a name edited in the seed file.
- Search answers in < 300 ms on the homelab host.

## Handoff notes
- `catalog.Food` (one model file); `search_name` is the name lowercased without accents, set in `save()`.
  A check constraint ties `source` to its owner: `usda` has `usda_id` and no household, `custom` the reverse.
- Seed: `apps/catalog/seed/foods.csv` (390 foods, nutrients from USDA SR Legacy 2018-04). Edit a row and deploy
  to fix it; `load_foods` upserts by `usda_id` in one query and never deletes. The homelab `migrate` service runs it;
  so does `make run`. `.csv` files are exempt from the line-length check.
- API: `GET /api/v1/foods?q=` (up to 50 `{id, name}`, blank query → `[]`), `GET /api/v1/foods/{id}` (nutrients
  per 100 g, null = unknown). Both require a session and only see curated foods.
- SPA: `pages/FoodsPage` (query kept in `?q=`, search on submit), `pages/FoodPage`; API calls in `api/foods.ts`;
  "Foods" link in the header.
