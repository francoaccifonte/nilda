import { fireEvent, screen, waitFor } from "@testing-library/react";

import type { LogLine } from "../api/log";
import { ARROZ_LINE, stubApi, TOMATE, renderWithAuth } from "../test-utils";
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
  renderWithAuth(
    <ul>
      <LineItem line={line} apply={apply} />
    </ul>,
  );
  return { fetch, apply };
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
