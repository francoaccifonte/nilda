import { Navigate, Route, Routes } from "react-router";

import { useAuth } from "./auth/context";
import LogoutButton from "./auth/LogoutButton";
import RequireAnon from "./auth/RequireAnon";
import BaseLayout from "./components/BaseLayout";
import DashboardPage from "./pages/DashboardPage";
import HomePage from "./pages/HomePage";
import LoginPage from "./pages/LoginPage";
import SignUpPage from "./pages/SignUpPage";

export default function App() {
  const { me, loading } = useAuth();

  return (
    <BaseLayout actions={me && <LogoutButton />}>
      {!loading && (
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
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </BaseLayout>
  );
}
