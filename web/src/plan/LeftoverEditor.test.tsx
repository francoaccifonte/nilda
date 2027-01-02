import { fireEvent, screen, waitFor } from "@testing-library/react";

import {
  PIZZA_DINNER,
  renderWithAuth,
  stubApi,
  type Reply,
} from "../test-utils";
import LeftoverEditor from "./LeftoverEditor";
import type { PlanSlot } from "./LeftoversPicker";

afterEach(() => vi.unstubAllGlobals());

const LEFTOVERS = {
  ...PIZZA_DINNER,
  date: "2027-01-02",
  meal_type: "lunch" as const,
  food: null,
  amount: null,
  unit: null,
  grams: null,
  note: "",
  people: 2,
  recipe: { id: 4, name: "Tarta de papa", deleted: false },
  leftover_of: { date: "2027-01-01", meal_type: "dinner" as const },
};
const OTHER = { ...LEFTOVERS, date: "2027-01-03", people: 1 };
const slot = (meal: PlanSlot["meal"]): PlanSlot => ({
  date: meal!.date,
  mealType: meal!.meal_type,
  label: "",
  meal,
});
const SLOTS = [slot(PIZZA_DINNER), slot(LEFTOVERS), slot(OTHER)];
const SOURCE = "/planned-meals/2027-01-01/dinner/leftovers";

function show(replies: Record<string, Reply[]> = {}) {
  const fetch = stubApi({ [SOURCE]: [[200, []]], ...replies });
  const onChange = vi.fn();
  const onReplace = vi.fn();
  renderWithAuth(
    <LeftoverEditor
      meal={LEFTOVERS}
      slots={SLOTS}
      onChange={onChange}
      onReplace={onReplace}
    />,
  );
  return { fetch, onChange, onReplace };
}

const editPeople = (value: string) => {
  const people = screen.getByLabelText("People");
  fireEvent.change(people, { target: { value } });
  fireEvent.blur(people);
};

test("shows the recipe read-only and the people", () => {
  show();

  expect(screen.getByText("leftovers: Tarta de papa")).toBeInTheDocument();
  expect(screen.queryByRole("combobox")).toBeNull();
  expect(screen.getByLabelText("People")).toHaveValue(2);
});

test("people save through the source's leftovers, keeping the others", async () => {
  const { fetch, onChange } = show();

  editPeople("3");

  await waitFor(() => expect(onChange).toHaveBeenCalledWith(LEFTOVERS));
  expect(fetch).toHaveBeenCalledWith(
    `/api/v1${SOURCE}`,
    expect.objectContaining({
      method: "PUT",
      body: JSON.stringify({
        targets: [
          { date: "2027-01-02", meal_type: "lunch", people: 3 },
          { date: "2027-01-03", meal_type: "lunch" },
        ],
      }),
    }),
  );
});

test("unchanged people save nothing", () => {
  const { fetch } = show();

  fireEvent.blur(screen.getByLabelText("People"));

  expect(fetch).not.toHaveBeenCalled();
});

test("shows the API's error as is", async () => {
  const { onChange } = show({
    [SOURCE]: [[422, { detail: "People must be at least 1" }]],
  });

  editPeople("0");

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "People must be at least 1",
  );
  expect(onChange).not.toHaveBeenCalled();
});

test("shows a generic error when offline", async () => {
  show({ [SOURCE]: ["offline"] });

  editPeople("3");

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("clearing removes the leftovers", async () => {
  const { onChange } = show();

  fireEvent.click(screen.getByRole("button", { name: "Clear" }));

  await waitFor(() => expect(onChange).toHaveBeenCalledWith(null));
});

test("asks to plan something else", () => {
  const { onReplace } = show();

  fireEvent.click(screen.getByRole("button", { name: "Plan something else" }));

  expect(onReplace).toHaveBeenCalled();
});
