import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import PageHeader from "../components/PageHeader";

export default function HomePage() {
  const { t } = useTranslation();

  return (
    <>
      <PageHeader title={t("home.title")} />
      <p className="mt-6">{t("home.tagline")}</p>
      <nav className="mt-6 flex items-center gap-5">
        <Link
          to="/accounts/signup/"
          className="inline-flex min-h-11 items-center bg-ink px-4 font-semibold text-paper"
        >
          {t("auth.signUp")}
        </Link>
        <Link
          to="/accounts/login/"
          className="flex min-h-11 items-center underline"
        >
          {t("auth.logIn")}
        </Link>
      </nav>
    </>
  );
}
