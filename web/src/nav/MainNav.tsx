import { useTranslation } from "react-i18next";
import { NavLink } from "react-router";

const ITEMS = [
  { to: "/log/", label: "log.link" },
  { to: "/plan/", label: "plan.link" },
  { to: "/recipes/", label: "recipes.link" },
  { to: "/foods/", label: "foods.link" },
  { to: "/settings/", label: "settings.link" },
] as const;

/** The numbered list of the app's sections; the open one is highlighted. */
export default function MainNav() {
  const { t } = useTranslation();

  return (
    <nav aria-label={t("nav.label")}>
      <ol>
        {ITEMS.map(({ to, label }, index) => (
          <li key={to} className="border-b border-rule-soft">
            <NavLink
              to={to}
              className="flex min-h-11 items-baseline py-2.5 aria-[current=page]:font-semibold aria-[current=page]:text-accent"
            >
              <span
                aria-hidden="true"
                className="w-6 shrink-0 text-xs font-normal text-muted"
              >
                {String(index + 1).padStart(2, "0")}
              </span>
              {t(label)}
            </NavLink>
          </li>
        ))}
      </ol>
    </nav>
  );
}
