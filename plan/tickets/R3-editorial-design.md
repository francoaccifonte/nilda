# R3 — Editorial design: tokens, shell and components

## Status
Done — #63

The UI moves to the "Editorial" look chosen on the design canvas
(https://claude.ai/artifact/VADNBeFaJgDqS1cscfNwSF, artboards "F · Editorial" and "G · Editorial — Recipes"). It
should read like a family cookbook: white paper, black hairlines, serif headings, one red accent, almost no boxes.
This ticket builds the foundation; R4 restyles the pages on top of it. No charts or visualizations for now.

## Design spec

### Colors (only these)
| Token | Value | Use |
|---|---|---|
| `paper` | `#FFFFFF` | Page background |
| `ink` | `#111111` | Text, primary buttons, major rules (1px) |
| `muted` | `#6B6B6B` | Secondary text, labels |
| `rule` | `#DADADA` | Section dividers |
| `rule-soft` | `#EEEEEE` | Row dividers inside a section |
| `accent` | `#D2381F` | Active nav item, eyebrow labels, add-actions, incomplete/missing data, errors |

### Type
- Display serif: Newsreader (variable, with italics). Page titles, section and meal headings, recipe names, big
  numbers, the wordmark (italic 600).
- Text sans: Inter Tight (variable). Everything else.
- Self-hosted via pinned `@fontsource-variable/newsreader` and `@fontsource-variable/inter-tight`; no requests to
  Google Fonts.
- Scale:
  - Page title: serif 56px/1, weight 400, tracking -0.03em.
  - Section heading: serif 30px, weight 400.
  - Item name (e.g. a recipe in a list): serif 22px.
  - Body: sans 15–16px.
  - Secondary text: sans 13px, `muted`.
  - Eyebrow: sans 12px, 600, uppercase, tracking 0.12em; `accent` above a page title, `muted` elsewhere.
- Numbers keep the font of their context; big figures (day total) are serif 48px.

### Shape
- No cards, shadows, radii or tinted surfaces. Structure comes from rules: 1px `ink` under the page header and
  around major blocks, `rule` between sections, `rule-soft` between rows.
- Spacing on a 4px grid; sections pad 20–24px vertically; main column padding 32px 48px; content max-width ~1060px.
- Touch targets at least 44px tall.

### Shell (`BaseLayout`)
- Left sidebar, 200–220px wide, 1px `ink` right border:
  - The italic serif wordmark "Nilda".
  - A numbered nav list: a `muted` "01" to "06" before each label, a `rule-soft` line under each row, and the active
    item in 600 weight and `accent`.
  - At the bottom, behind a 1px `ink` top rule: the household name and an underlined "Switch household" link. Log
    out goes here too.
- Below 768px the sidebar turns into a top bar: the wordmark, plus a menu button that opens the same list.
- Page header pattern:
  - Left: an eyebrow, then the serif title.
  - Right: actions.
  - A 1px `ink` rule under the header.

### Components
- `Button`:
  - primary: solid `ink`, white text, square corners.
  - secondary: plain text in `ink`, underlined on hover.
  - add/inline actions: text in `accent`, 600 weight, a "+ " prefix.
- Text fields: no box, a 1px `ink` bottom border, a sans uppercase eyebrow label. Search inputs show an italic serif
  placeholder.
- Checkbox: native, `accent-color: accent`.
- `Card`: becomes a section with a rule and no box; its title uses the section heading style.
- `Tabs`: sans labels; the active tab gets a 2px `ink` underline; the tablist sits on a `rule` line.
- `Dialog`: white with a 1px `ink` border and no radius or shadow; the backdrop is `ink` at 40%.
- Lists: rows split by `rule-soft`. The name sits left, the value right, in `accent` when missing ("No data",
  "Incomplete").

## Scope
- Tokens in `web/src/components/tokens.css` (Tailwind `@theme`), replacing the brand green.
- The fonts.
- `BaseLayout` with the sidebar and the mobile top bar; nav moves out of `App.tsx` into its own component.
- The shared components in `web/src/components/` restyled as above. Pages get only the changes they need to keep
  working.

## Acceptance criteria
- No colors outside the tokens above anywhere in `web/src`.
- Every page renders in the new shell, at 1280px and 390px wide.
- Text contrast is at least 4.5:1 (`muted` on `paper` passes).
- The tests of the changed components pass, including the mobile menu opening and closing.
- `make lint test` passes.

## Handoff notes
- Only six color tokens exist (`--color-*: initial`); fonts are pinned Newsreader and Inter Tight 5.3.1, self-hosted.
- Nav moved to `web/src/nav/MainNav.tsx` and `HouseholdMenu.tsx`; `PageHeader` added for R4.
- Deviation: the nav has 4 items, not 6 (Plan and Groceries pages didn't exist yet). No shared List component.
