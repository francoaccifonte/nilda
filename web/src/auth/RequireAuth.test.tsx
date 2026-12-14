import { screen } from "@testing-library/react";

import { ME, renderWithAuth } from "../test-utils";
import RequireAuth from "./RequireAuth";

test("renders its children for a logged-in user", () => {
  renderWithAuth(<RequireAuth>settings</RequireAuth>, { me: ME });

  expect(screen.getByText("settings")).toBeInTheDocument();
});

test("sends a visitor to the login page", () => {
  renderWithAuth(<RequireAuth>settings</RequireAuth>);

  expect(screen.getByText("at /accounts/login/")).toBeInTheDocument();
});
