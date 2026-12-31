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
          className="min-h-11 border border-ink px-3 text-ink aria-pressed:bg-ink aria-pressed:text-paper"
        >
          {name}
        </button>
      ))}
    </div>
  );
}
