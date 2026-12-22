import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import type { LogLine } from "../api/log";
import { ARROZ_LINE, stubApi } from "../test-utils";
import LineItem from "./LineItem";

afterEach(() => vi.unstubAllGlobals());

function open(line: LogLine = ARROZ_LINE, applied = true) {
  const fetch = stubApi();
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

test("shows the food, then time, grams and kcal", () => {
  open();

  const item = screen.getByRole("listitem");
  expect(item).toHaveTextContent("Arroz blanco, cocido");
  expect(item).toHaveTextContent("13:00200 g260 kcal");
  expect(screen.queryByText("Incomplete")).toBeNull();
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
  fireEvent.change(screen.getByLabelText("Grams"), {
    target: { value: "150" },
  });
  fireEvent.change(screen.getByLabelText("Time"), {
    target: { value: "08:30" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  await waitFor(() => expect(screen.queryByRole("form")).toBeNull());
  expect(apply).toHaveBeenCalledTimes(1);
  expect(bodyOf(fetch, "PATCH")).toEqual({
    food_id: 3,
    amount: 150,
    ate_at: "08:30",
  });
});

test("an emptied time is cleared", async () => {
  const { fetch } = open();
  edit();

  fireEvent.change(screen.getByLabelText("Time"), { target: { value: "" } });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  await waitFor(() => expect(bodyOf(fetch, "PATCH").ate_at).toBeNull());
});

test("a failed edit stays open", async () => {
  const { apply } = open(ARROZ_LINE, false);
  edit();

  fireEvent.click(screen.getByRole("button", { name: "Save" }));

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

test("cancelling closes the edit without saving", () => {
  const { fetch } = open();
  edit();

  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

  expect(screen.queryByRole("form")).toBeNull();
  expect(fetch).not.toHaveBeenCalled();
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
