import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import type { LogLine } from "../api/log";
import { ARROZ_LINE, stubApi, TOMATE } from "../test-utils";
import LineItem from "./LineItem";

afterEach(() => vi.unstubAllGlobals());

const CHERRIES = {
  ...ARROZ_LINE,
  amount: 3,
  unit: "portion" as const,
  portion: { id: 9, description: "1 cherry" },
  grams: 51,
};

function open(line: LogLine = ARROZ_LINE, applied = true) {
  const fetch = stubApi({ "/foods/3": [[200, { ...TOMATE, id: 3 }]] });
  const apply = vi.fn(async () => applied);
  render(
    <ul>
      <LineItem line={line} apply={apply} />
    </ul>,
  );
  return { fetch, apply };
}

const bodyOf = (fetch: ReturnType<typeof stubApi>, method: string) =>
  JSON.parse(
    fetch.mock.calls.find(([, init]) => init?.method === method)![1]!
      .body as string,
  );

function edit() {
  fireEvent.click(
    screen.getByRole("button", { name: "Edit Arroz blanco, cocido" }),
  );
}

async function save() {
  const button = screen.getByRole("button", { name: "Save" });
  await waitFor(() => expect(button).toBeEnabled());
  fireEvent.click(button);
}

test("shows the food, then time, grams and kcal", () => {
  open();

  const item = screen.getByRole("listitem");
  expect(item).toHaveTextContent("Arroz blanco, cocido");
  expect(item).toHaveTextContent("13:00200 g260 kcal");
  expect(screen.queryByText("Incomplete")).toBeNull();
});

test.each([
  [
    { ...ARROZ_LINE, amount: 0.2, unit: "kg" as const },
    "13:000.2 kg200 g260 kcal",
  ],
  [CHERRIES, "13:003 × 1 cherry51 g260 kcal"],
])("shows what was entered, then its grams", (line, text) => {
  open(line);

  expect(screen.getByRole("listitem")).toHaveTextContent(text);
});

test("an unknown kcal shows as unknown and incomplete", () => {
  const totals = { ...ARROZ_LINE.totals, kcal: null, incomplete: true };
  open({ ...ARROZ_LINE, ate_at: null, totals });

  expect(screen.getByText("— kcal")).toBeInTheDocument();
  expect(screen.getByText("Incomplete")).toBeInTheDocument();
});

test("edits the grams and time in place", async () => {
  const { fetch, apply } = open();
  edit();

  expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(
    "Arroz blanco, cocido",
  );
  fireEvent.change(screen.getByLabelText("Amount"), {
    target: { value: "150" },
  });
  fireEvent.change(screen.getByLabelText("Time"), {
    target: { value: "08:30" },
  });
  await save();

  await waitFor(() => expect(screen.queryByRole("form")).toBeNull());
  expect(apply).toHaveBeenCalledTimes(1);
  expect(bodyOf(fetch, "PATCH")).toEqual({
    food_id: 3,
    amount: 150,
    unit: "g",
    portion_id: null,
    ate_at: "08:30",
  });
});

test("edits a portion line in place", async () => {
  const { fetch } = open(CHERRIES);
  edit();

  expect(screen.getByLabelText("Amount")).toHaveValue(3);
  await screen.findByRole("option", { name: "1 cherry" });
  expect(screen.getByLabelText("Unit")).toHaveValue("portion:9");
  fireEvent.change(screen.getByLabelText("Unit"), { target: { value: "kg" } });
  await save();

  await waitFor(() =>
    expect(bodyOf(fetch, "PATCH")).toMatchObject({
      amount: 3,
      unit: "kg",
      portion_id: null,
    }),
  );
});

test("another food starts again at grams", async () => {
  const fetch = stubApi({
    "/foods/3": [[200, { ...TOMATE, id: 3 }]],
    "/foods?q=pera": [[200, [{ id: 4, name: "Pera" }]]],
  });
  render(
    <ul>
      <LineItem line={CHERRIES} apply={vi.fn(async () => true)} />
    </ul>,
  );
  edit();

  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "pera" },
  });
  fireEvent.click(await screen.findByRole("option", { name: "Pera" }));

  expect(screen.getByLabelText("Unit")).toHaveValue("g");
  await save();
  await waitFor(() =>
    expect(bodyOf(fetch, "PATCH")).toMatchObject({
      food_id: 4,
      unit: "g",
      portion_id: null,
    }),
  );
});

test("an emptied time is cleared", async () => {
  const { fetch } = open();
  edit();

  fireEvent.change(screen.getByLabelText("Time"), { target: { value: "" } });
  await save();

  await waitFor(() => expect(bodyOf(fetch, "PATCH").ate_at).toBeNull());
});

test("a failed edit stays open", async () => {
  const { apply } = open(ARROZ_LINE, false);
  edit();

  await save();

  await waitFor(() => expect(apply).toHaveBeenCalled());
  expect(screen.getByRole("form")).toBeInTheDocument();
});

test("saving waits for a food to be picked", () => {
  open();
  edit();

  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "Arr" },
  });

  expect(screen.getByRole("button", { name: "Save" })).toBeDisabled();
});

test("saving waits for the food's portions to load", async () => {
  open(CHERRIES);
  edit();

  expect(screen.getByRole("button", { name: "Save" })).toBeDisabled();
  await screen.findByRole("option", { name: "1 cherry" });
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("cancelling closes the edit without saving", () => {
  const { fetch } = open();
  edit();

  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

  expect(screen.queryByRole("form")).toBeNull();
  expect(fetch).not.toHaveBeenCalledWith(
    "/api/v1/log/items/5",
    expect.anything(),
  );
});

test("cancelling forgets the food picked", async () => {
  stubApi({ "/foods?q=pera": [[200, [{ id: 4, name: "Pera" }]]] });
  render(
    <ul>
      <LineItem line={ARROZ_LINE} apply={vi.fn(async () => true)} />
    </ul>,
  );
  edit();
  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "pera" },
  });
  fireEvent.click(await screen.findByRole("option", { name: "Pera" }));

  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  edit();

  expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(
    "Arroz blanco, cocido",
  );
});

test("deletes without asking", async () => {
  const { fetch, apply } = open();

  fireEvent.click(
    screen.getByRole("button", { name: "Delete Arroz blanco, cocido" }),
  );

  await waitFor(() => expect(apply).toHaveBeenCalledTimes(1));
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/log/items/5",
    expect.objectContaining({ method: "DELETE" }),
  );
});
