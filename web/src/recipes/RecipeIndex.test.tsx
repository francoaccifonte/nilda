import { screen, within } from "@testing-library/react";

import i18n from "../i18n";
import { renderWithAuth } from "../test-utils";
import RecipeIndex from "./RecipeIndex";

afterEach(() => i18n.changeLanguage("en"));

const recipe = (id: number, name: string, incomplete = false) => ({
  id,
  name,
  incomplete,
});

function groups() {
  return screen.getAllByRole("heading", { level: 2 }).map((heading) => ({
    letter: heading.textContent,
    names: within(heading.closest("section")!)
      .getAllByRole("link")
      .map((link) => link.textContent),
  }));
}

test("groups the recipes by first letter, sorted", () => {
  renderWithAuth(
    <RecipeIndex
      recipes={[
        recipe(1, "Tarta de papa"),
        recipe(2, "guiso"),
        recipe(3, "Arroz con leche"),
        recipe(4, "Tortilla"),
      ]}
    />,
  );

  expect(groups()).toEqual([
    { letter: "A", names: ["Arroz con leche"] },
    { letter: "G", names: ["guiso"] },
    { letter: "T", names: ["Tarta de papa", "Tortilla"] },
  ]);
  expect(screen.getByRole("link", { name: "guiso" })).toHaveAttribute(
    "href",
    "/recipes/2/",
  );
});

test("an accented first letter files under its plain letter", () => {
  renderWithAuth(
    <RecipeIndex recipes={[recipe(1, "Empanadas"), recipe(2, "Éclair")]} />,
  );

  expect(groups()).toEqual([{ letter: "E", names: ["Éclair", "Empanadas"] }]);
});

test("an emoji first letter stays whole", () => {
  renderWithAuth(<RecipeIndex recipes={[recipe(1, "🥧 Tarta")]} />);

  expect(groups()).toEqual([{ letter: "🥧", names: ["🥧 Tarta"] }]);
});

test("in Spanish, Ñ is a letter of its own", async () => {
  await i18n.changeLanguage("es-AR");

  renderWithAuth(
    <RecipeIndex recipes={[recipe(1, "Ñoquis"), recipe(2, "Nachos")]} />,
  );

  expect(groups()).toEqual([
    { letter: "N", names: ["Nachos"] },
    { letter: "Ñ", names: ["Ñoquis"] },
  ]);
});

test("marks only the incomplete recipes, in the accent", () => {
  renderWithAuth(
    <RecipeIndex recipes={[recipe(1, "Guiso", true), recipe(2, "Tarta")]} />,
  );

  expect(
    screen.getByRole("link", { name: "Guiso Incomplete" }),
  ).toBeInTheDocument();
  const [guiso, tarta] = screen.getAllByRole("listitem");
  expect(within(guiso).getByText("Incomplete")).toHaveClass("text-accent");
  expect(tarta).not.toHaveTextContent("Incomplete");
});

test("an empty list shows no letters", () => {
  renderWithAuth(<RecipeIndex recipes={[]} />);

  expect(screen.queryByRole("heading")).toBeNull();
});
