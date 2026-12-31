import { fireEvent, screen, within } from "@testing-library/react";

import type { Meal } from "../api/log";
import { logDay, renderWithAuth } from "../test-utils";
import MealSection from "./MealSection";

const [breakfast, lunch] = logDay().meals;

function open(meal: Meal, name: string) {
  renderWithAuth(<MealSection meal={meal} date="2026-12-21" apply={vi.fn()} />);
  return screen.getByRole("region", { name });
}

test("shows the meal's kcal and lines, and opens a form to add one", () => {
  const section = open(lunch, "Lunch");

  expect(within(section).getAllByText("260 kcal")).toHaveLength(2);
  expect(within(section).getAllByRole("listitem")).toHaveLength(1);
  expect(within(section).queryByRole("form")).toBeNull();

  const add = within(section).getByRole("button", { name: "Add to Lunch" });
  fireEvent.click(add);

  expect(add).toHaveAttribute("aria-expanded", "true");
  expect(
    within(section).getByRole("form", { name: "Add to Lunch" }),
  ).toBeInTheDocument();
});

test("the add action closes the form again", () => {
  const section = open(lunch, "Lunch");
  const add = within(section).getByRole("button", { name: "Add to Lunch" });

  fireEvent.click(add);
  fireEvent.click(add);

  expect(add).toHaveAttribute("aria-expanded", "false");
  expect(within(section).queryByRole("form")).toBeNull();
});

test("an empty meal lists nothing but can be added to", () => {
  const section = open(breakfast, "Breakfast");

  expect(within(section).queryByRole("list")).toBeNull();
  expect(within(section).getByText("0 kcal")).toBeInTheDocument();
  fireEvent.click(
    within(section).getByRole("button", { name: "Add to Breakfast" }),
  );
  expect(
    within(section).getByRole("form", { name: "Add to Breakfast" }),
  ).toBeInTheDocument();
});

test("an incomplete meal shows its kcal in the accent", () => {
  const section = open(
    { ...lunch, totals: { ...lunch.totals, kcal: null, incomplete: true } },
    "Lunch",
  );

  expect(within(section).getByText("— kcal")).toHaveClass("text-accent");
});
