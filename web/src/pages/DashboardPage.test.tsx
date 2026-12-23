import { screen } from "@testing-library/react";

import { ME, renderWithAuth } from "../test-utils";
import DashboardPage from "./DashboardPage";

test("shows the household name and an empty state", () => {
  renderWithAuth(<DashboardPage />, { me: ME });

  expect(
    screen.getByRole("heading", { level: 1, name: "Casa" }),
  ).toBeInTheDocument();
  expect(screen.getByText("Nothing here yet.")).toBeInTheDocument();
});

test("offers the owner an invite link", () => {
  renderWithAuth(<DashboardPage />, { me: ME });

  expect(
    screen.getByRole("button", { name: "Create invite link" }),
  ).toBeInTheDocument();
});

test("offers no invite link to other members", () => {
  const household = { ...ME.household, role: "member" };
  renderWithAuth(<DashboardPage />, { me: { ...ME, household } });

  expect(screen.queryByRole("button")).toBeNull();
});
