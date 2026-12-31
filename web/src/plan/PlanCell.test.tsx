import { fireEvent, screen, waitFor } from "@testing-library/react";

import type { PlannedMeal } from "../api/plannedMeals";
import { PIZZA_DINNER, renderWithAuth, stubApi, TOMATE } from "../test-utils";
import type { PlanSlot } from "./LeftoversPicker";
import PlanCell from "./PlanCell";

afterEach(() => vi.unstubAllGlobals());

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

test("shows a food meal with its amount, note and people", () => {
  show(PIZZA_DINNER);

  expect(screen.getByRole("button")).toHaveTextContent(
    "DinnerPizza300 gAna's birthday4 people",
  );
});

test("shows a portion amount", () => {
  show({
    ...PIZZA_DINNER,
    amount: 2,
    unit: "portion",
    portion: { id: 9, name: "1 slice" },
  });

  expect(screen.getByText("2 × 1 slice")).toBeInTheDocument();
});

test("shows a deleted recipe's name", () => {
  show({
    ...PIZZA_DINNER,
    food: null,
    amount: null,
    unit: null,
    grams: null,
    note: "",
    people: 1,
    recipe: { id: 4, name: "Tarta de papa", deleted: true },
  });

  expect(screen.getByRole("button")).toHaveTextContent(
    "DinnerTarta de papaDeleted recipe1 person",
  );
});

test("shows an empty slot", () => {
  show(null);

  expect(screen.getByRole("button")).toHaveTextContent("DinnerNothing planned");
});

test("edits the slot in a dialog", async () => {
  show(PIZZA_DINNER);

  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));

  expect(
    screen.getByRole("dialog", { name: "Dinner · Friday, 1 Jan" }),
  ).toBeInTheDocument();
  expect(screen.getByLabelText("Note")).toHaveValue("Ana's birthday");
  fireEvent.click(screen.getByRole("button", { name: "Done" }));
  expect(screen.queryByRole("dialog")).toBeNull();
});

test("closes once the meal is cleared", async () => {
  const onChange = show(PIZZA_DINNER);
  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));

  fireEvent.click(screen.getByRole("button", { name: "Clear" }));

  await waitFor(() => expect(onChange).toHaveBeenCalled());
  expect(screen.queryByRole("dialog")).toBeNull();
});

test("stays open showing why clearing failed", async () => {
  const onChange = show(PIZZA_DINNER, [404, { detail: "Not Found" }]);
  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));

  fireEvent.click(screen.getByRole("button", { name: "Clear" }));

  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
  expect(screen.getByRole("dialog")).toBeInTheDocument();
  expect(onChange).not.toHaveBeenCalled();
});

test("closing with an edit pending saves it", async () => {
  const onChange = show(PIZZA_DINNER, [
    200,
    { ...PIZZA_DINNER, note: "Party" },
  ]);
  fireEvent.click(screen.getByRole("button", { name: /Dinner/ }));
  await screen.findByRole("option", { name: "1 cherry" });

  fireEvent.change(screen.getByLabelText("Note"), {
    target: { value: "Party" },
  });
  screen.getByRole("dialog").dispatchEvent(new Event("close"));

  await waitFor(() => expect(onChange).toHaveBeenCalled());
  expect(screen.queryByRole("dialog")).toBeNull();
});
