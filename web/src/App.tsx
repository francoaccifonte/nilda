import { useTranslation } from "react-i18next";
import { Link, Navigate, Route, Routes } from "react-router";

import { GENERIC_ERROR } from "./api/errors";
import { useAuth } from "./auth/context";
import LogoutButton from "./auth/LogoutButton";
import RequireAnon from "./auth/RequireAnon";
import RequireAuth from "./auth/RequireAuth";
import BaseLayout from "./components/BaseLayout";
import Button from "./components/Button";
import DashboardPage from "./pages/DashboardPage";
import HomePage from "./pages/HomePage";
import LoginPage from "./pages/LoginPage";
import SettingsPage from "./pages/SettingsPage";
import SignUpPage from "./pages/SignUpPage";

export default function App() {
  const { t } = useTranslation();
  const { me, status, retry } = useAuth();

  return (
    <BaseLayout
      actions={
        me && (
          <div className="flex items-center gap-3">
            <Link to="/settings/" className="underline">
              {t("settings.link")}
            </Link>
            <LogoutButton />
          </div>
        )
      }
    >
      {status === "error" && (
        <div role="alert" className="flex items-center gap-3">
          <p>{GENERIC_ERROR}</p>
          <Button onClick={retry}>{t("auth.retry")}</Button>
        </div>
      )}
      {status === "ready" && (
        <Routes>
          <Route path="/" element={me ? <DashboardPage /> : <HomePage />} />
          <Route
            path="/accounts/signup/"
            element={
              <RequireAnon>
                <SignUpPage />
              </RequireAnon>
            }
          />
          <Route
            path="/accounts/login/"
            element={
              <RequireAnon>
                <LoginPage />
              </RequireAnon>
            }
          />
          <Route
            path="/settings/"
            element={
              <RequireAuth>
                <SettingsPage />
              </RequireAuth>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </BaseLayout>
  );
}
