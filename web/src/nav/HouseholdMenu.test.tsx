import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth } from "../test-utils";
import HouseholdMenu from "./HouseholdMenu";

const CABIN = { id: 2, name: "Cabin", role: "member", time_zone: "UTC" };

test("shows the household and a way to log out", () => {
  renderWithAuth(<HouseholdMenu />, { me: ME });

  expect(screen.getByText("Casa")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Log out" })).toBeInTheDocument();
});

test("a single household offers no switch", () => {
  renderWithAuth(<HouseholdMenu />, { me: ME });

  expect(screen.queryByRole("link", { name: "Switch household" })).toBeNull();
});

test("a member of several households can switch", async () => {
  renderWithAuth(<HouseholdMenu />, {
    me: { ...ME, households: [...ME.households, CABIN] },
  });

  fireEvent.click(screen.getByRole("link", { name: "Switch household" }));

  expect(await screen.findByText("at /households/")).toBeInTheDocument();
});

test("names no household before one is picked", () => {
  renderWithAuth(<HouseholdMenu />, {
    me: { ...ME, household: null, households: [...ME.households, CABIN] },
  });

  expect(screen.queryByText("Casa")).toBeNull();
  expect(
    screen.getByRole("link", { name: "Switch household" }),
  ).toBeInTheDocument();
});
