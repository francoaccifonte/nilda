import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import MainNav from "./MainNav";

function renderAt(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <MainNav />
    </MemoryRouter>,
  );
}

test("numbers the sections in order", () => {
  renderAt("/");

  const items = screen.getAllByRole("listitem");
  expect(items.map((item) => item.textContent)).toEqual([
    "01Log",
    "02Plan",
    "03Recipes",
    "04Foods",
    "05Settings",
  ]);
  expect(screen.getByRole("link", { name: "Recipes" })).toHaveAttribute(
    "href",
    "/recipes/",
  );
});

test("marks the open section as the current page", () => {
  renderAt("/foods/7/");

  expect(screen.getByRole("link", { name: "Foods" })).toHaveAttribute(
    "aria-current",
    "page",
  );
});

test("marks no section on a page outside them", () => {
  renderAt("/households/");

  for (const link of screen.getAllByRole("link")) {
    expect(link).not.toHaveAttribute("aria-current");
  }
});
