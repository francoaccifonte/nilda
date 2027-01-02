import { fireEvent, screen } from "@testing-library/react";

import type { PlannedMeal } from "../api/plannedMeals";
import { PIZZA_DINNER, renderWithAuth, stubApi, TOMATE } from "../test-utils";
import type { PlanSlot } from "./LeftoversPicker";
import PlanCell from "./PlanCell";

afterEach(() => vi.unstubAllGlobals());

const TARTA = {
  ...PIZZA_DINNER,
  food: null,
  amount: null,
  unit: null,
  grams: null,
  note: "",
  people: 2,
  recipe: { id: 4, name: "Tarta de papa", deleted: false },
  cooked_servings: 2,
};

const SATURDAY_LUNCH: PlanSlot = {
  date: "2027-01-02",
  mealType: "lunch",
  label: "Sat, Jan 2 · Lunch",
  meal: null,
};

function show(meal: PlannedMeal | null, slot: [number, object?] = [204]) {
  stubApi({
    "/foods/1": [[200, TOMATE]],
    "/planned-meals/2027-01-01/dinner": [slot],
  });
  const onChange = vi.fn();
  renderWithAuth(
    <PlanCell
      date="2027-01-01"
      day="Friday, 1 Jan"
      mealType="dinner"
      meal={meal}
      slots={[SATURDAY_LUNCH]}
      onChange={onChange}
    />,
  );
  return onChange;
}

test("shows a recipe meal's cooked servings when they differ from people", () => {
  show({ ...TARTA, cooked_servings: 4 });

  expect(screen.getByRole("button")).toHaveTextContent(
    "DinnerTarta de papa4 servings cooked2 people",
  );
});

test("hides cooked servings equal to people", () => {
  show(TARTA);

  expect(screen.queryByText(/cooked/)).toBeNull();
});

test("shows leftovers with their recipe", () => {
  show({
    ...TARTA,
    cooked_servings: null,
    leftover_of: { date: "2026-12-31", meal_type: "dinner" },
  });

  expect(screen.getByRole("button")).toHaveTextContent(
    "Dinnerleftovers: Tarta de papa2 people",
  );
});

test("offers cooking extra for a recipe meal", () => {
  show(TARTA);

  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));

  expect(
    screen.getByRole("checkbox", { name: "Sat, Jan 2 · Lunch" }),
  ).toBeInTheDocument();
});

test("doesn't offer cooking extra for a food", () => {
  show(PIZZA_DINNER);

  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));

  expect(screen.queryByRole("checkbox")).toBeNull();
});

test("doesn't offer cooking extra for leftovers", () => {
  show({
    ...TARTA,
    cooked_servings: null,
    leftover_of: { date: "2026-12-31", meal_type: "dinner" },
  });

  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));

  expect(screen.queryByRole("checkbox")).toBeNull();
});

test("edits leftovers read-only until asked to plan something else", () => {
  show({
    ...TARTA,
    cooked_servings: null,
    leftover_of: { date: "2026-12-31", meal_type: "dinner" },
  });
  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));
  expect(screen.queryByRole("combobox")).toBeNull();

  fireEvent.click(screen.getByRole("button", { name: "Plan something else" }));

  expect(screen.getByRole("combobox")).toHaveValue("");
});
