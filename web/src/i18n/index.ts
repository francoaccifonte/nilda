import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "./locales/en.json";
import esAR from "./locales/es-AR.json";

export const LANGUAGES = {
  en: "English",
  "es-AR": "Español",
} as const;

void i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, "es-AR": { translation: esAR } },
  lng: "en",
  fallbackLng: "en",
  supportedLngs: Object.keys(LANGUAGES),
  interpolation: { escapeValue: false },
});

export default i18n;
