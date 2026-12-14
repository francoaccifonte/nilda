import { screen } from "@testing-library/react";

import { ME, renderWithAuth } from "../test-utils";
import RequireAnon from "./RequireAnon";

test("renders its children for a visitor", () => {
  renderWithAuth(<RequireAnon>form</RequireAnon>);

  expect(screen.getByText("form")).toBeInTheDocument();
});

test("sends a logged-in user to the dashboard", () => {
  renderWithAuth(<RequireAnon>form</RequireAnon>, { me: ME });

  expect(screen.getByText("at /")).toBeInTheDocument();
});
