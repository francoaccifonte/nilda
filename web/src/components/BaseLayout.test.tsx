import { fireEvent, render, screen, within } from "@testing-library/react";
import type { ReactNode } from "react";
import { Link, MemoryRouter, useNavigate } from "react-router";

import BaseLayout from "./BaseLayout";

function Nav() {
  const navigate = useNavigate();
  return (
    <nav aria-label="Main">
      <Link to="/log/">Log</Link>
      <button type="button" onClick={() => navigate("/accounts/login/")}>
        Log out
      </button>
      <button type="button" onClick={() => navigate(-1)}>
        Back
      </button>
      <button type="button">Stay</button>
    </nav>
  );
}

function renderLayout(nav?: ReactNode) {
  render(
    <MemoryRouter initialEntries={["/", "/today/"]} initialIndex={1}>
      <BaseLayout nav={nav}>
        <p>content</p>
      </BaseLayout>
    </MemoryRouter>,
  );
}

function renderWithNav() {
  renderLayout(<Nav />);
  return screen.getByRole("button", { name: "Menu" });
}

/** The nav the menu button opens, apart from the sidebar's. */
function menu() {
  const button = screen.getByRole("button", { expanded: true });
  return document.getElementById(button.getAttribute("aria-controls")!);
}

test("renders the wordmark and wraps children in main", () => {
  renderLayout();

  expect(screen.getByRole("banner")).toHaveTextContent("Nilda");
  expect(screen.getByRole("main")).toContainElement(
    screen.getByText("content"),
  );
});

test("without a nav there is no menu button", () => {
  renderLayout();

  expect(screen.queryByRole("button")).toBeNull();
  expect(screen.queryByRole("navigation")).toBeNull();
});

test("the sidebar shows the nav, and the menu starts closed", () => {
  const button = renderWithNav();

  expect(screen.getAllByRole("navigation")).toHaveLength(1);
  expect(button).toHaveAttribute("aria-expanded", "false");
});

test("the menu button opens the nav, and closes it again", () => {
  const button = renderWithNav();

  fireEvent.click(button);
  expect(button).toHaveAttribute("aria-expanded", "true");
  expect(button).toHaveAccessibleName("Close");
  expect(within(menu()!).getByRole("link", { name: "Log" })).toBeVisible();

  fireEvent.click(button);
  expect(button).toHaveAttribute("aria-expanded", "false");
  expect(button).toHaveAccessibleName("Menu");
  expect(screen.getAllByRole("navigation")).toHaveLength(1);
});

test("following a link closes the menu", () => {
  const button = renderWithNav();

  fireEvent.click(button);
  fireEvent.click(within(menu()!).getByRole("link", { name: "Log" }));

  expect(button).toHaveAttribute("aria-expanded", "false");
  expect(screen.getAllByRole("navigation")).toHaveLength(1);
});

test.each(["Log out", "Back"])("navigating with %s closes the menu", (name) => {
  const button = renderWithNav();

  fireEvent.click(button);
  fireEvent.click(within(menu()!).getByRole("button", { name }));

  expect(button).toHaveAttribute("aria-expanded", "false");
  expect(screen.getAllByRole("navigation")).toHaveLength(1);
});

test("other clicks in the menu leave it open", () => {
  const button = renderWithNav();

  fireEvent.click(button);
  fireEvent.click(within(menu()!).getByRole("button", { name: "Stay" }));

  expect(button).toHaveAttribute("aria-expanded", "true");
});
