import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";

export default function BaseLayout({
  children,
  actions,
}: {
  children: ReactNode;
  actions?: ReactNode;
}) {
  const { t } = useTranslation();

  return (
    <div className="min-h-screen bg-brand-50 font-sans text-gray-900">
      <header className="bg-brand-600 px-6 py-4 text-xl font-semibold text-white">
        <div className="flex flex-wrap items-center justify-between gap-2">
          {t("app.name")}
          <div className="text-base font-normal">{actions}</div>
        </div>
      </header>
      <main className="mx-auto max-w-3xl p-6">{children}</main>
    </div>
  );
}
