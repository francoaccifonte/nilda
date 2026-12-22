import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import { ARROZ_LINE, stubApi } from "../test-utils";
import LineItem from "./LineItem";

afterEach(() => vi.unstubAllGlobals());

const TARTA_LINE = {
  ...ARROZ_LINE,
  food_id: null,
  food_name: null,
  recipe_id: 4,
  recipe_name: "Tarta de papa",
  amount: 1.5,
  unit: "serving" as const,
  grams: null,
};

function open(line = TARTA_LINE) {
  const fetch = stubApi();
  const apply = vi.fn(async () => true);
  render(
    <MemoryRouter>
      <ul>
        <LineItem line={line} apply={apply} />
      </ul>
    </MemoryRouter>,
  );
  return { fetch, apply };
}

test("shows the recipe, linked, and the servings eaten, without grams", () => {
  open();

  expect(screen.getByRole("link", { name: "Tarta de papa" })).toHaveAttribute(
    "href",
    "/recipes/4/",
  );
  const item = screen.getByRole("listitem");
  expect(item).toHaveTextContent("1.5 servings");
  expect(item).not.toHaveTextContent(" g");
});

test("one serving says so", () => {
  open({ ...TARTA_LINE, amount: 1 });

  expect(screen.getByRole("listitem")).toHaveTextContent("1 serving");
});

test("edits the servings of the recipe", async () => {
  const { fetch } = open();

  fireEvent.click(screen.getByRole("button", { name: "Edit Tarta de papa" }));
  expect(screen.getByLabelText("Unit")).toHaveValue("serving");
  fireEvent.change(screen.getByLabelText("Amount"), {
    target: { value: "2" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  await waitFor(() =>
    expect(fetch).toHaveBeenCalledWith(
      "/api/v1/log/items/5",
      expect.objectContaining({ method: "PATCH" }),
    ),
  );
  const patch = fetch.mock.calls.find(([, init]) => init?.method === "PATCH")!;
  expect(JSON.parse(patch[1]!.body as string)).toEqual({
    recipe_id: 4,
    amount: 2,
    unit: "serving",
    portion_id: null,
    ate_at: "13:00",
  });
});
