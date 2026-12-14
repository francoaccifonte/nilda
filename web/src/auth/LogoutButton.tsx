import { useState } from "react";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router";

import { csrf, logOut } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import Button from "../components/Button";
import { useAuth } from "./context";

export default function LogoutButton() {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);

  async function click() {
    setError(null);
    try {
      let response = await logOut();
      if (response.status === 403) {
        // Stale or missing CSRF token: fetch a new one and retry once.
        await csrf();
        response = await logOut();
      }
      // 401: the session had already expired.
      if (response.status !== 204 && response.status !== 401) {
        setError(errorDetail(response.data));
        return;
      }
    } catch {
      setError(GENERIC_ERROR);
      return;
    }
    setMe(null);
    void navigate("/accounts/login/");
  }

  return (
    <div className="flex items-center gap-3">
      {error && <span role="alert">{error}</span>}
      <Button variant="secondary" onClick={() => void click()}>
        {t("auth.logOut")}
      </Button>
    </div>
  );
}
