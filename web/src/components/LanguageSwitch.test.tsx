import { fireEvent, render, screen } from "@testing-library/react";

import i18n from "../i18n";
import LanguageSwitch from "./LanguageSwitch";

afterEach(() => i18n.changeLanguage("en"));

test("marks the active language and switches on click", async () => {
  render(<LanguageSwitch />);

  expect(screen.getByRole("button", { name: "English" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );

  fireEvent.click(screen.getByRole("button", { name: "Español" }));

  expect(
    await screen.findByRole("group", { name: "Idioma" }),
  ).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Español" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
});
