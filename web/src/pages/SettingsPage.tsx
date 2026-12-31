import { useState } from "react";
import { useTranslation } from "react-i18next";

import { useAuth } from "../auth/context";
import PageHeader from "../components/PageHeader";
import Tabs from "../components/Tabs";
import HouseholdForm from "../household/HouseholdForm";
import PlanDefaultsForm from "../household/PlanDefaultsForm";
import AccountForm from "../settings/AccountForm";

type TabId = "account" | "household" | "planDefaults";

export default function SettingsPage() {
  const { t } = useTranslation();
  const { me } = useAuth();
  const [active, setActive] = useState<TabId>("account");
  const [dirty, setDirty] = useState(false);
  const household = me!.household;

  const tabs: { id: TabId; label: string }[] = [
    { id: "account", label: t("settings.account") },
  ];
  if (household)
    tabs.push(
      { id: "household", label: t("household.title") },
      { id: "planDefaults", label: t("planDefaults.title") },
    );

  return (
    <>
      <PageHeader title={t("settings.title")} />
      <div className="pt-6">
        <Tabs
          tabs={tabs}
          active={active}
          onSelect={setActive}
          lockedReason={dirty ? t("settings.unsaved") : undefined}
        >
          {active === "account" && <AccountForm onDirtyChange={setDirty} />}
          {active === "household" && (
            <HouseholdForm
              householdId={household!.id}
              onDirtyChange={setDirty}
            />
          )}
          {active === "planDefaults" && (
            <PlanDefaultsForm
              householdId={household!.id}
              onDirtyChange={setDirty}
            />
          )}
        </Tabs>
      </div>
    </>
  );
}
