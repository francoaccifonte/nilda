import { useId, useState, type ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { useLocation } from "react-router";

/**
 * The page shell: a sidebar with the wordmark and `nav`, which below 768px
 * turns into a top bar whose menu button opens `nav`. Any navigation closes
 * the menu.
 */
export default function BaseLayout({
  children,
  nav,
}: {
  children: ReactNode;
  nav?: ReactNode;
}) {
  const { t } = useTranslation();
  const { key } = useLocation();
  // The location the menu was opened at; it is open only while still there.
  const [openAt, setOpenAt] = useState<string | null>(null);
  const open = openAt === key;
  const menu = useId();

  return (
    <div className="min-h-screen bg-paper font-sans text-ink md:flex">
      <header className="flex flex-col border-b border-ink px-5 md:sticky md:top-0 md:h-screen md:w-[210px] md:shrink-0 md:gap-8 md:overflow-y-auto md:border-r md:border-b-0 md:px-6 md:py-8">
        <div className="flex min-h-14 items-center justify-between">
          <span className="font-serif text-[32px] font-semibold tracking-[-0.02em] italic">
            {t("app.name")}
          </span>
          {nav && (
            <button
              type="button"
              aria-expanded={open}
              aria-controls={menu}
              onClick={() => setOpenAt(open ? null : key)}
              className="min-h-11 font-semibold md:hidden"
            >
              {t(open ? "nav.close" : "nav.open")}
            </button>
          )}
        </div>
        {nav && (
          <div className="hidden flex-1 flex-col gap-8 md:flex">{nav}</div>
        )}
        {open && (
          <div id={menu} className="flex flex-col gap-6 pb-6 md:hidden">
            {nav}
          </div>
        )}
      </header>
      <main className="max-w-[1060px] min-w-0 flex-1 px-5 py-6 md:px-12 md:py-8">
        {children}
      </main>
    </div>
  );
}
