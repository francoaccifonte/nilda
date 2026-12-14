import { useTranslation } from "react-i18next";

import { LANGUAGES, type Language } from "../i18n";

export default function LanguageSwitch({
  value,
  onChange,
}: {
  value: Language;
  onChange: (language: Language) => void;
}) {
  const { t } = useTranslation();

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
          aria-pressed={value === code}
          onClick={() => onChange(code as Language)}
          className="rounded border border-brand-600 px-3 py-1 text-brand-700 aria-pressed:bg-brand-600 aria-pressed:text-white"
        >
          {name}
        </button>
      ))}
    </div>
  );
}
