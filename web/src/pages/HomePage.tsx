import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import LanguageSwitch from "../components/LanguageSwitch";

export default function HomePage() {
  const { t } = useTranslation();

  return (
    <>
      <h1 className="text-2xl font-bold text-brand-700">{t("home.title")}</h1>
      <p className="mt-2">{t("home.tagline")}</p>
      <nav className="mt-4 flex gap-4 text-brand-700 underline">
        <Link to="/accounts/signup/">{t("auth.signUp")}</Link>
        <Link to="/accounts/login/">{t("auth.logIn")}</Link>
      </nav>
      <LanguageSwitch />
    </>
  );
}
