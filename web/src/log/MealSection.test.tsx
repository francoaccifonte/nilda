import { screen, within } from "@testing-library/react";

import { logDay, renderWithAuth } from "../test-utils";
import MealSection from "./MealSection";

const [breakfast, lunch] = logDay().meals;

function open(meal: typeof lunch, name: string) {
  renderWithAuth(<MealSection meal={meal} date="2026-12-21" apply={vi.fn()} />);
  return screen.getByRole("region", { name });
}

test("shows the meal's totals, lines and a form to add one", () => {
  const section = open(lunch, "Lunch");

  expect(within(section).getByText("Protein 5.4 g")).toBeInTheDocument();
  expect(within(section).getAllByRole("listitem")).toHaveLength(1);
  expect(
    within(section).getByRole("form", { name: "Add to Lunch" }),
  ).toBeInTheDocument();
});

test("an empty meal lists nothing but can be added to", () => {
  const section = open(breakfast, "Breakfast");

  expect(within(section).queryByRole("list")).toBeNull();
  expect(within(section).getByText("0 kcal")).toBeInTheDocument();
  expect(
    within(section).getByRole("form", { name: "Add to Breakfast" }),
  ).toBeInTheDocument();
});
