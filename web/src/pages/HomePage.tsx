import { useTranslation } from "react-i18next";
import { Link } from "react-router";

export default function HomePage() {
  const { t } = useTranslation();

  return (
    <>
      <h1 className="text-2xl font-bold text-ink">{t("home.title")}</h1>
      <p className="mt-2">{t("home.tagline")}</p>
      <nav className="mt-4 flex gap-4 text-ink underline">
        <Link to="/accounts/signup/">{t("auth.signUp")}</Link>
        <Link to="/accounts/login/">{t("auth.logIn")}</Link>
      </nav>
    </>
  );
}
