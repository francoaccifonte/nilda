# B0F — i18n

## Scope
- i18n: `react-i18next` (`en`, `es-AR`); lint fails on literal UI strings. Django gettext moved to B1D.
- Language switch on the home page.

## Acceptance criteria
- Switching language to Español changes the home page text.
- A literal UI string makes `make lint` fail.

## Handoff notes
- `web/src/i18n/`: `index.ts` initialises i18next (`en` default, `LANGUAGES` endonym map), all locales bundled in `locales/*.json`; imported in `main.tsx` and `test-setup.ts`. Switch is live (`changeLanguage`, no reload); the choice is not persisted yet (B1D user setting).
- `LanguageSwitch` (design system) is rendered on `HomePage`.
- `eslint-plugin-i18next` `no-literal-string` (JSX text) is an error in `make lint`; off for `*.test.*`. Add new strings to both locale files.
- Django gettext moved to B1D.
