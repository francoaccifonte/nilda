import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import i18n from "../i18n";
import HomePage from "./HomePage";

afterEach(() => i18n.changeLanguage("en"));

test("renders the home heading", () => {
  render(<HomePage />, { wrapper: MemoryRouter });

  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
    "Plan your household's meals",
  );
});

test("switching to Español translates the home page", async () => {
  render(<HomePage />, { wrapper: MemoryRouter });

  fireEvent.click(screen.getByRole("button", { name: "Español" }));

  expect(await screen.findByRole("heading", { level: 1 })).toHaveTextContent(
    "Planificá las comidas de tu hogar",
  );
});
