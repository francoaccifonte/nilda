import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";

export default function BaseLayout({ children }: { children: ReactNode }) {
  const { t } = useTranslation();

  return (
    <div className="min-h-screen bg-brand-50 font-sans text-gray-900">
      <header className="bg-brand-600 px-6 py-4 text-xl font-semibold text-white">
        {t("app.name")}
      </header>
      <main className="mx-auto max-w-3xl p-6">{children}</main>
    </div>
  );
}
