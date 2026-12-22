import { act, fireEvent, render, screen } from "@testing-library/react";

import type { FoodSummary } from "../api/foods";
import { stubApi, type Reply } from "../test-utils";
import FoodCombobox, { DEBOUNCE_MS } from "./FoodCombobox";

beforeEach(() => vi.useFakeTimers());
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

const ARROZ = { id: 1, name: "Arroz blanco, cocido" };
const ARVEJA = { id: 2, name: "Arveja" };

function open(
  replies: Record<string, Reply[]> = {},
  value: FoodSummary | null = null,
) {
  const fetch = stubApi({
    "/foods?q=ar": [[200, [ARROZ, ARVEJA]]],
    ...replies,
  });
  const onChange = vi.fn();
  render(<FoodCombobox label="Food" value={value} onChange={onChange} />);
  return { fetch, onChange, input: screen.getByRole("combobox") };
}

async function type(input: HTMLElement, text: string) {
  fireEvent.change(input, { target: { value: text } });
  await act(() => vi.advanceTimersByTimeAsync(DEBOUNCE_MS));
}

test("searches once the typing pauses, from two characters", async () => {
  const { fetch, input } = open();

  fireEvent.change(input, { target: { value: "a" } });
  fireEvent.change(input, { target: { value: "ar" } });
  await act(() => vi.advanceTimersByTimeAsync(DEBOUNCE_MS - 1));
  expect(fetch).not.toHaveBeenCalled();
  await act(() => vi.advanceTimersByTimeAsync(1));

  expect(fetch).toHaveBeenCalledTimes(1);
  expect(screen.getAllByRole("option").map((o) => o.textContent)).toEqual([
    ARROZ.name,
    ARVEJA.name,
  ]);
  expect(input).toHaveAttribute("aria-expanded", "true");
});

test("one character searches nothing and closes the list", async () => {
  const { fetch, input } = open();
  await type(input, "ar");

  await type(input, "a");

  expect(fetch).toHaveBeenCalledTimes(1);
  expect(screen.queryByRole("listbox")).toBeNull();
});

test("picks a food with the keyboard", async () => {
  const { onChange, input } = open();
  await type(input, "ar");

  fireEvent.keyDown(input, { key: "ArrowDown" });
  fireEvent.keyDown(input, { key: "ArrowDown" });
  fireEvent.keyDown(input, { key: "ArrowUp" });
  expect(screen.getByRole("option", { name: ARROZ.name })).toHaveAttribute(
    "aria-selected",
    "true",
  );
  fireEvent.keyDown(input, { key: "Enter" });

  expect(onChange).toHaveBeenLastCalledWith(ARROZ);
  expect(input).toHaveValue(ARROZ.name);
  expect(screen.queryByRole("listbox")).toBeNull();
});

test("picks a food with a click", async () => {
  const { onChange, input } = open();
  await type(input, "ar");

  fireEvent.click(screen.getByRole("option", { name: ARVEJA.name }));

  expect(onChange).toHaveBeenLastCalledWith(ARVEJA);
});

test("changing the text drops the pick", async () => {
  const { onChange, input } = open({}, { id: 9, name: "Tomate" });
  expect(input).toHaveValue("Tomate");

  await type(input, "Tomat");

  expect(onChange).toHaveBeenLastCalledWith(null);
});

test.each(["Escape", "blur"])("%s closes the list", async (how) => {
  const { input } = open();
  await type(input, "ar");

  if (how === "blur") fireEvent.blur(input);
  else fireEvent.keyDown(input, { key: how });

  expect(screen.queryByRole("listbox")).toBeNull();
});

test.each<[string, Reply]>([
  ["500", [500]],
  ["network failure", "offline"],
])("a search that gets a %s lists nothing", async (_, reply) => {
  const { input } = open({ "/foods?q=ar": [reply] });

  await type(input, "ar");

  expect(screen.queryByRole("listbox")).toBeNull();
});
