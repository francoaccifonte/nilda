# B8 — Barcode lookup (Open Food Facts)

## Scope
- Infrastructure adapter for Open Food Facts product API (timeouts, custom User-Agent per OFF policy, retries once).
- Scan from phone camera (browser `BarcodeDetector`, fallback to a pinned JS decoder) or type the code.
- Hit → create/reuse `Food(source=off, barcode=…)` with nutrients per 100 g; miss or missing nutrients →
  prefilled custom-food form with the barcode, saved household-scoped.
- Usable from the food search, the meal log and recipe ingredient pickers.
- Food search with no result offers "Search Open Food Facts" (explicit action, OFF allows 10 searches/min);
  picking a product creates/reuses its `Food(source=off)`.
- Attribution to Open Food Facts (ODbL) on OFF foods.

## Acceptance criteria
- Scanning an Argentine product present in OFF (e.g. barcode `7790787004744`) adds it to the log with OFF macros.
- Scanning an unknown barcode opens the label form; the saved food is found on the next scan.
- OFF unreachable → user sees the manual form within 5 s; error logged with request id.
- Adapter has a contract test against recorded OFF responses.

## Handoff notes
