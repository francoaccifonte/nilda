import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "./locales/en.json";
import esAR from "./locales/es-AR.json";
// The planning keys live apart, keeping each file short.
import planEn from "./locales/plan.en.json";
import planEsAR from "./locales/plan.es-AR.json";

export const LANGUAGES = {
  en: "English",
  "es-AR": "Español",
} as const;

export type Language = keyof typeof LANGUAGES;

/** The first of the browser's languages that we support, else English. */
export function detectLanguage(languages: readonly string[]): Language {
  const match = languages.find((language) => /^(en|es)\b/i.test(language));
  return match?.toLowerCase().startsWith("es") ? "es-AR" : "en";
}

i18n.on("languageChanged", (language) => {
  document.documentElement.lang = language;
});

void i18n.use(initReactI18next).init({
  resources: {
    en: { translation: { ...en, plan: planEn } },
    "es-AR": { translation: { ...esAR, plan: planEsAR } },
  },
  lng: detectLanguage(navigator.languages),
  fallbackLng: "en",
  supportedLngs: Object.keys(LANGUAGES),
  interpolation: { escapeValue: false },
});

export default i18n;
