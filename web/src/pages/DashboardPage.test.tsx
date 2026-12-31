import { screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, WINDOW } from "../test-utils";
import DashboardPage from "./DashboardPage";

afterEach(() => vi.unstubAllGlobals());

beforeEach(() => {
  stubApi({ "/planned-meals/current-window": [[200, WINDOW]] });
});

test("proposes planning the current window", async () => {
  renderWithAuth(<DashboardPage />, { me: ME });

  expect(
    await screen.findByRole("link", { name: "Plan the meals" }),
  ).toHaveAttribute("href", "/plan/?from=2026-12-27&to=2027-01-02");
});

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

test("offers no invite link to other members", async () => {
  const household = { ...ME.household, role: "member" };
  renderWithAuth(<DashboardPage />, { me: { ...ME, household } });

  expect(screen.queryByRole("button")).toBeNull();
  await screen.findByRole("link", { name: "Plan the meals" });
});
