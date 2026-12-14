import { render, screen } from "@testing-library/react";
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

test("is translated to the current language", async () => {
  await i18n.changeLanguage("es-AR");

  render(<HomePage />, { wrapper: MemoryRouter });

  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
    "Planificá las comidas de tu hogar",
  );
});
