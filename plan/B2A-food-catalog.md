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
