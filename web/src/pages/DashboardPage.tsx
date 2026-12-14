import { useTranslation } from "react-i18next";

import { useAuth } from "../auth/context";
import Card from "../components/Card";
import InviteLink from "../invites/InviteLink";

export default function DashboardPage() {
  const { t } = useTranslation();
  const { me } = useAuth();

  return (
    <Card title={me?.household?.name}>
      <p>{t("dashboard.empty")}</p>
      {me?.household?.role === "owner" && (
        <InviteLink householdId={me.household.id} />
      )}
    </Card>
  );
}
