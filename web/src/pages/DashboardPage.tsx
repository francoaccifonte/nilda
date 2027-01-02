import { useTranslation } from "react-i18next";

import { useAuth } from "../auth/context";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import InviteLink from "../invites/InviteLink";
import PlanPromptCard from "../plan/PlanPromptCard";

export default function DashboardPage() {
  const { t } = useTranslation();
  const { me } = useAuth();

  return (
    <>
      <PageHeader title={me?.household?.name ?? ""} />
      <PlanPromptCard />
      <Card>
        <p>{t("dashboard.empty")}</p>
        {me?.household?.role === "owner" && (
          <InviteLink householdId={me.household.id} />
        )}
      </Card>
    </>
  );
}
