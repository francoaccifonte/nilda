import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import App from "./App";
import AuthProvider from "./auth/AuthProvider";
import { ME, PIZZA_DINNER, stubApi, WINDOW, type Reply } from "./test-utils";

afterEach(() => vi.unstubAllGlobals());

function renderAt(
  path: string,
  me: Reply,
  replies: Record<string, Reply[]> = {},
) {
  stubApi({ "/auth/me": [me], ...replies });
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

test("a logged-in user plans the current window from the dashboard", async () => {
  renderAt("/", [200, ME], {
    "/planned-meals/current-window": [[200, WINDOW]],
    "/planned-meals?from=2026-12-27&to=2027-01-02": [
      [200, { meals: [PIZZA_DINNER], days: [] }],
    ],
  });

  fireEvent.click(await screen.findByRole("link", { name: "Plan the meals" }));

  expect(await screen.findByText("Ana's birthday")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Plan" })).toHaveAttribute(
    "aria-current",
    "page",
  );
});

test("a visitor is sent from the plan to the login page", async () => {
  renderAt("/plan/", [401, { detail: "Unauthorized" }]);

  expect(
    await screen.findByRole("heading", { name: "Log in" }),
  ).toBeInTheDocument();
});
