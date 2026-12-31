import { fireEvent, screen, waitFor } from "@testing-library/react";

import type { PlannedMeal } from "../api/plannedMeals";
import {
  PIZZA_DINNER,
  renderWithAuth,
  stubApi,
  TOMATE,
  type Reply,
} from "../test-utils";
import MealEditor from "./MealEditor";

afterEach(() => vi.unstubAllGlobals());

const SLOT = "/planned-meals/2027-01-01/dinner";

function open(meal: PlannedMeal | null = PIZZA_DINNER, replies: Reply[] = []) {
  const fetch = stubApi({
    "/foods/1": [[200, TOMATE]],
    "/recipes?q=tarta": [
      [200, [{ id: 4, name: "Tarta de papa", incomplete: false }]],
    ],
    "/foods?q=tarta": [[200, []]],
    "/foods?q=tom": [[200, [{ id: 1, name: "Tomate", source: "usda" }]]],
    "/recipes?q=tom": [[200, []]],
    [SLOT]: replies.length ? replies : [[200, PIZZA_DINNER]],
  });
  const onChange = vi.fn();
  const { setMe } = renderWithAuth(
    <MealEditor
      date="2027-01-01"
      mealType="dinner"
      meal={meal}
      onChange={onChange}
    />,
  );
  return { fetch, onChange, setMe };
}

const puts = (fetch: ReturnType<typeof stubApi>) =>
  fetch.mock.calls
    .filter(([, init]) => init?.method === "PUT")
    .map(([, init]) => JSON.parse(init!.body as string));

function type(label: string, value: string) {
  const field = screen.getByLabelText(label);
  fireEvent.change(field, { target: { value } });
  fireEvent.blur(field);
}

test("a picked food waits for its amount", async () => {
  const { fetch } = open({
    ...PIZZA_DINNER,
    food: null,
    amount: null,
    unit: null,
    grams: null,
    recipe: { id: 4, name: "Tarta de papa", deleted: true },
  });
  expect(screen.getByRole("combobox")).toHaveValue("Tarta de papa");

  fireEvent.change(screen.getByRole("combobox"), { target: { value: "tom" } });
  fireEvent.click(await screen.findByRole("option", { name: "Tomate" }));
  await screen.findByRole("option", { name: "1 cherry" });
  expect(puts(fetch)).toEqual([]);

  type("Amount", "2");

  await waitFor(() =>
    expect(puts(fetch)).toEqual([
      {
        note: "Ana's birthday",
        people: 4,
        food_id: 1,
        amount: 2,
        unit: "g",
        portion_id: null,
      },
    ]),
  );
});

test("emptying the food saves the meal as note-only", async () => {
  const { fetch } = open();

  fireEvent.change(screen.getByRole("combobox", { name: "Food or recipe" }), {
    target: { value: "" },
  });

  await waitFor(() =>
    expect(puts(fetch)).toEqual([{ note: "Ana's birthday", people: 4 }]),
  );
});

test("emptying the food of a meal without a note shows the API's error", async () => {
  open({ ...PIZZA_DINNER, note: "" }, [
    [422, { detail: "A meal needs a recipe, a food or a note" }],
  ]);

  fireEvent.change(screen.getByRole("combobox", { name: "Food or recipe" }), {
    target: { value: "" },
  });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "A meal needs a recipe, a food or a note",
  );
});

test("emptying an empty slot's search saves nothing", () => {
  const { fetch } = open(null);
  const search = screen.getByRole("combobox", { name: "Food or recipe" });

  fireEvent.change(search, { target: { value: "to" } });
  fireEvent.change(search, { target: { value: "" } });

  expect(puts(fetch)).toEqual([]);
});
