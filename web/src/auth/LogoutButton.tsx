import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router";

import { logOut } from "../api/auth";
import Button from "../components/Button";
import { useAuth } from "./context";

export default function LogoutButton() {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const navigate = useNavigate();

  async function click() {
    const { status } = await logOut();
    // 401: the session had already expired.
    if (status !== 204 && status !== 401) return;
    setMe(null);
    void navigate("/accounts/login/");
  }

  return (
    <Button variant="secondary" onClick={() => void click()}>
      {t("auth.logOut")}
    </Button>
  );
}
