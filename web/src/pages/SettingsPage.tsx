import { useState } from "react";
import { useTranslation } from "react-i18next";

import { updateMe } from "../api/auth";
import { GENERIC_ERROR } from "../api/errors";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import Card from "../components/Card";
import LanguageSwitch from "../components/LanguageSwitch";
import HouseholdForm from "../household/HouseholdForm";
import PlanDefaultsForm from "../household/PlanDefaultsForm";

export default function SettingsPage() {
  const { t } = useTranslation();
  const { me, setMe } = useAuth();
  const [language, setLanguage] = useState(me!.language);
  const [failed, setFailed] = useState(false);
  const [pending, setPending] = useState(false);

  async function save() {
    setFailed(false);
    setPending(true);
    try {
      const { status } = await updateMe({ language });
      if (status === 200) return window.location.reload();
      // The session expired: RequireAuth sends the user to log in.
      if (status === 401) return setMe(null);
      setFailed(true);
    } catch {
      setFailed(true);
    }
    setPending(false);
  }

  return (
    <>
      <Card title={t("settings.title")}>
        <LanguageSwitch value={language} onChange={setLanguage} />
        {failed && (
          <p role="alert" className="mt-3 text-red-700">
            {GENERIC_ERROR}
          </p>
        )}
        <div className="mt-4">
          <Button onClick={() => void save()} disabled={pending}>
            {t("settings.save")}
          </Button>
        </div>
        {me!.household && <HouseholdForm householdId={me!.household.id} />}
      </Card>
      {me!.household && (
        <div className="mt-4">
          <PlanDefaultsForm
            key={me!.household.id}
            householdId={me!.household.id}
          />
        </div>
      )}
    </>
  );
}
