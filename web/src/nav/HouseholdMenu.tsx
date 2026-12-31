import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { useAuth } from "../auth/context";
import LogoutButton from "../auth/LogoutButton";

/** The current household, a way to switch it, and logging out. */
export default function HouseholdMenu() {
  const { t } = useTranslation();
  const { me } = useAuth();

  return (
    <div className="mt-auto flex flex-col items-start border-t border-ink pt-3 text-[13px]">
      {me?.household && (
        <span className="font-semibold">{me.household.name}</span>
      )}
      {me && me.households.length > 1 && (
        <Link
          to="/households/"
          className="flex min-h-11 items-center underline"
        >
          {t("households.switch")}
        </Link>
      )}
      <LogoutButton />
    </div>
  );
}
