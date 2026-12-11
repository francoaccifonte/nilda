import { useTranslation } from "react-i18next";

import LanguageSwitch from "../components/LanguageSwitch";

export default function HomePage() {
  const { t } = useTranslation();

  return (
    <>
      <h1 className="text-2xl font-bold text-brand-700">{t("home.title")}</h1>
      <p className="mt-2">{t("home.tagline")}</p>
      <LanguageSwitch />
    </>
  );
}
