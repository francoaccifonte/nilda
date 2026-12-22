import { act, fireEvent, screen } from "@testing-library/react";

import { stubApi, type Reply, renderWithAuth } from "../test-utils";
import FoodCombobox, { DEBOUNCE_MS } from "./FoodCombobox";

beforeEach(() => vi.useFakeTimers());
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

const TARTA = { id: 1, name: "Tarta de papa", incomplete: false };
const PAPA = { id: 1, name: "Papa" };

function open(replies: Record<string, Reply[]> = {}, withNew = true) {
  const fetch = stubApi({
    "/recipes?q=papa": [[200, [TARTA]]],
    "/foods?q=papa": [[200, [PAPA]]],
    ...replies,
  });
  const onChange = vi.fn();
  const onNewRecipe = vi.fn();
  renderWithAuth(
    <FoodCombobox
      label="Food"
      onChange={onChange}
      withRecipes
      onNewRecipe={withNew ? onNewRecipe : undefined}
    />,
  );
  return { fetch, onChange, onNewRecipe, input: screen.getByRole("combobox") };
}

async function type(input: HTMLElement, text: string) {
  fireEvent.change(input, { target: { value: text } });
  await act(() => vi.advanceTimersByTimeAsync(DEBOUNCE_MS));
}

const options = () => screen.getAllByRole("option").map((o) => o.textContent);

test("lists recipes first, marked, then foods, then the new recipe option", async () => {
  const { input } = open();

  await type(input, "papa");

  expect(options()).toEqual([
    "Tarta de papaRecipe",
    "Papa",
    "New home-made recipe",
  ]);
});

test("picking a recipe says it's a recipe", async () => {
  const { input, onChange } = open();
  await type(input, "papa");

  fireEvent.click(screen.getByRole("option", { name: /Tarta de papa/ }));

  expect(onChange).toHaveBeenLastCalledWith({
    id: 1,
    name: "Tarta de papa",
    recipe: true,
  });
  expect(input).toHaveValue("Tarta de papa");
});

test("the new recipe option shows even when nothing matches", async () => {
  const { input, onNewRecipe } = open({
    "/recipes?q=xyz": [[200, []]],
    "/foods?q=xyz": [[200, []]],
  });
  await type(input, "xyz");

  fireEvent.click(screen.getByRole("option", { name: "New home-made recipe" }));

  expect(onNewRecipe).toHaveBeenCalled();
  expect(screen.queryByRole("listbox")).toBeNull();
});

test("the new recipe option is picked with the keyboard too", async () => {
  const { input, onNewRecipe } = open();
  await type(input, "papa");

  for (let i = 0; i < 3; i++) fireEvent.keyDown(input, { key: "ArrowDown" });
  fireEvent.keyDown(input, { key: "Enter" });

  expect(onNewRecipe).toHaveBeenCalled();
});

test("a failed recipe search still lists the foods, and says why", async () => {
  const { input } = open({ "/recipes?q=papa": [[500, {}]] }, false);

  await type(input, "papa");

  expect(options()).toEqual(["Papa"]);
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});
