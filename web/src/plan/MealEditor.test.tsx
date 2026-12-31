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

test("saves a changed amount when leaving the field", async () => {
  const { fetch, onChange } = open();
  await screen.findByRole("option", { name: "1 cherry" });

  type("Amount", "250");

  await waitFor(() => expect(onChange).toHaveBeenCalledWith(PIZZA_DINNER));
  expect(puts(fetch)).toEqual([
    {
      note: "Ana's birthday",
      people: 4,
      food_id: 1,
      amount: 250,
      unit: "g",
      portion_id: null,
    },
  ]);
});

test("saves a unit change at once, with its portion", async () => {
  const { fetch } = open();
  await screen.findByRole("option", { name: "1 cherry" });

  fireEvent.change(screen.getByLabelText("Unit"), {
    target: { value: "portion:9" },
  });

  await waitFor(() =>
    expect(puts(fetch)).toEqual([
      expect.objectContaining({ unit: "portion", portion_id: 9 }),
    ]),
  );
});

test("leaving an unchanged field saves nothing", async () => {
  const { fetch } = open();
  await screen.findByRole("option", { name: "1 cherry" });

  fireEvent.blur(screen.getByLabelText("Note"));

  expect(puts(fetch)).toEqual([]);
});

test("saves a note-only meal without people, for the API to default", async () => {
  const { fetch } = open(null);

  expect(screen.queryByLabelText("Amount")).toBeNull();
  expect(screen.queryByRole("button", { name: "Clear" })).toBeNull();
  type("Note", "Eat out");

  await waitFor(() => expect(puts(fetch)).toEqual([{ note: "Eat out" }]));
});

test("saves a picked recipe for the people", async () => {
  const { fetch } = open(null);
  type("People", "3");
  await waitFor(() => expect(puts(fetch)).toHaveLength(1));

  fireEvent.change(screen.getByRole("combobox", { name: "Food or recipe" }), {
    target: { value: "tarta" },
  });
  fireEvent.click(await screen.findByRole("option", { name: /Tarta de papa/ }));

  await waitFor(() =>
    expect(puts(fetch)[1]).toEqual({ note: "", people: 3, recipe_id: 4 }),
  );
});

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

test("clears the meal", async () => {
  const { fetch, onChange } = open(PIZZA_DINNER, [[204]]);

  fireEvent.click(screen.getByRole("button", { name: "Clear" }));

  await waitFor(() => expect(onChange).toHaveBeenCalledWith(null));
  expect(fetch).toHaveBeenCalledWith(
    `/api/v1${SLOT}`,
    expect.objectContaining({ method: "DELETE" }),
  );
});

test("shows the API's error as is", async () => {
  const { onChange } = open(null, [
    [422, { detail: "A meal needs a recipe, a food or a note" }],
  ]);

  type("People", "2");

  expect(
    await screen.findByText("A meal needs a recipe, a food or a note"),
  ).toBeInTheDocument();
  expect(onChange).not.toHaveBeenCalled();
});

test("shows a generic error when offline", async () => {
  open(PIZZA_DINNER, ["offline"]);

  fireEvent.click(screen.getByRole("button", { name: "Clear" }));

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session signs out", async () => {
  const { setMe } = open(PIZZA_DINNER, [[401]]);

  fireEvent.click(screen.getByRole("button", { name: "Clear" }));

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
