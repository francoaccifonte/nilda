import { useTranslation } from "react-i18next";

import { LANGUAGES } from "../i18n";

export default function LanguageSwitch() {
  const { t, i18n } = useTranslation();

  return (
    <div
      role="group"
      aria-label={t("language.label")}
      className="mt-6 flex gap-2"
    >
      {Object.entries(LANGUAGES).map(([code, name]) => (
        <button
          key={code}
          type="button"
          aria-pressed={i18n.resolvedLanguage === code}
          onClick={() => void i18n.changeLanguage(code)}
          className="rounded border border-brand-600 px-3 py-1 text-brand-700 aria-pressed:bg-brand-600 aria-pressed:text-white"
        >
          {name}
        </button>
      ))}
    </div>
  );
}
