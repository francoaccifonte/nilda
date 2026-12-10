# B8 — Barcode lookup (Open Food Facts)

## Scope
- `catalog` infrastructure adapter for the Open Food Facts product API (timeouts, `OFF_USER_AGENT`, one retry).
- Scan from phone camera (`BarcodeDetector`, fallback to a pinned JS decoder) or type the code.
- Hit → create/reuse `Food(source=off, barcode=…)` with nutrients per 100 g and its OFF name in the product's
  language; miss or missing nutrients → prefilled custom-food form with the barcode, saved household-scoped.
- Available in food search, meal log and recipe ingredient pickers.
- ODbL attribution on OFF foods.

## Acceptance criteria
- Scanning an Argentine product present in OFF (e.g. `7790787004744`) adds it to the log with OFF macros.
- Scanning an unknown barcode opens the label form; the saved food is found on the next scan.
- OFF unreachable ⇒ manual form within 5 s; error logged with request id.
- Adapter contract test against recorded OFF responses.

## Handoff notes
