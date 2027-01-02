import { useTranslation } from "react-i18next";
import { Navigate, Route, Routes } from "react-router";

import { GENERIC_ERROR } from "./api/errors";
import { useAuth } from "./auth/context";
import RequireAnon from "./auth/RequireAnon";
import RequireAuth from "./auth/RequireAuth";
import BaseLayout from "./components/BaseLayout";
import Button from "./components/Button";
import HouseholdMenu from "./nav/HouseholdMenu";
import MainNav from "./nav/MainNav";
import DashboardPage from "./pages/DashboardPage";
import EditRecipePage from "./pages/EditRecipePage";
import EditFoodPage from "./pages/EditFoodPage";
import FoodPage from "./pages/FoodPage";
import FoodsPage from "./pages/FoodsPage";
import HomePage from "./pages/HomePage";
import HouseholdPickerPage from "./pages/HouseholdPickerPage";
import InvitePage from "./pages/InvitePage";
import LoginPage from "./pages/LoginPage";
import LogPage from "./pages/LogPage";
import NewFoodPage from "./pages/NewFoodPage";
import NewRecipePage from "./pages/NewRecipePage";
import PlanPage from "./pages/PlanPage";
import RecipePage from "./pages/RecipePage";
import RecipesPage from "./pages/RecipesPage";
import SettingsPage from "./pages/SettingsPage";
import SignUpPage from "./pages/SignUpPage";
import TodayLogPage from "./pages/TodayLogPage";

export default function App() {
  const { t } = useTranslation();
  const { me, status, retry } = useAuth();

  const start = me?.household ? <DashboardPage /> : <HouseholdPickerPage />;

  return (
    <BaseLayout
      nav={
        me && (
          <>
            <MainNav />
            <HouseholdMenu />
          </>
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
          <Route path="/" element={me ? start : <HomePage />} />
          <Route
            path="/households/"
            element={me ? <HouseholdPickerPage /> : <Navigate to="/" replace />}
          />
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
          <Route
            path="/foods/"
            element={
              <RequireAuth>
                <FoodsPage />
              </RequireAuth>
            }
          />
          <Route
            path="/foods/new/"
            element={
              <RequireAuth>
                <NewFoodPage />
              </RequireAuth>
            }
          />
          <Route
            path="/foods/:id/edit/"
            element={
              <RequireAuth>
                <EditFoodPage />
              </RequireAuth>
            }
          />
          <Route
            path="/foods/:id/"
            element={
              <RequireAuth>
                <FoodPage />
              </RequireAuth>
            }
          />
          <Route
            path="/recipes/"
            element={
              <RequireAuth>
                <RecipesPage />
              </RequireAuth>
            }
          />
          <Route
            path="/recipes/new/"
            element={
              <RequireAuth>
                <NewRecipePage />
              </RequireAuth>
            }
          />
          <Route
            path="/recipes/:id/edit/"
            element={
              <RequireAuth>
                <EditRecipePage />
              </RequireAuth>
            }
          />
          <Route
            path="/recipes/:id/"
            element={
              <RequireAuth>
                <RecipePage />
              </RequireAuth>
            }
          />
          <Route
            path="/log/"
            element={
              <RequireAuth>
                <TodayLogPage />
              </RequireAuth>
            }
          />
          <Route
            path="/log/:date/"
            element={
              <RequireAuth>
                <LogPage />
              </RequireAuth>
            }
          />
          <Route
            path="/plan/"
            element={
              <RequireAuth>
                <PlanPage />
              </RequireAuth>
            }
          />
          <Route path="/accounts/invite/:token/" element={<InvitePage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </BaseLayout>
  );
}
