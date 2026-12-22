import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TARTA } from "../test-utils";
import AddLineForm from "./AddLineForm";

afterEach(() => vi.unstubAllGlobals());

function open() {
  const fetch = stubApi({
    "/recipes?q=tarta": [
      [200, [{ id: 4, name: "Tarta de papa", incomplete: false }]],
    ],
    "/foods?q=tarta": [[200, []]],
    "/recipes": [
      [201, { ...TARTA, id: 7, name: "Tarta nueva", ingredients: [] }],
    ],
  });
  const apply = vi.fn(async () => true);
  renderWithAuth(
    <AddLineForm date="2026-12-21" mealType="lunch" apply={apply} />,
    { me: ME },
  );
  return { fetch, apply };
}

async function search() {
  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "tarta" },
  });
  await screen.findByRole("option", { name: "New home-made recipe" });
}

const posted = (fetch: ReturnType<typeof stubApi>, path: string) =>
  JSON.parse(
    fetch.mock.calls.find(([url]) => url === path)![1]!.body as string,
  );

test("logs a serving of a picked recipe", async () => {
  const { fetch } = open();
  await search();

  fireEvent.click(screen.getByRole("option", { name: /Tarta de papa/ }));
  expect(screen.getByLabelText("Amount")).toHaveValue(1);
  fireEvent.click(screen.getByRole("button", { name: "Add" }));

  await waitFor(() =>
    expect(posted(fetch, "/api/v1/log/2026-12-21/items")).toEqual({
      meal_type: "lunch",
      recipe_id: 4,
      amount: 1,
      unit: "serving",
      portion_id: null,
    }),
  );
});

test("creates a home-made recipe in a dialog, then logs it", async () => {
  const { fetch } = open();
  await search();

  fireEvent.click(screen.getByRole("option", { name: "New home-made recipe" }));
  const dialog = screen.getByRole("dialog", { name: "New home-made recipe" });
  expect(screen.getByLabelText("Name")).toHaveValue("");
  fireEvent.change(screen.getByLabelText("Name"), {
    target: { value: "Tarta nueva" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  await waitFor(() => expect(dialog).not.toBeInTheDocument());
  expect(posted(fetch, "/api/v1/recipes")).toMatchObject({
    name: "Tarta nueva",
  });
  expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(
    "Tarta nueva",
  );
  fireEvent.click(screen.getByRole("button", { name: "Add" }));
  await waitFor(() =>
    expect(posted(fetch, "/api/v1/log/2026-12-21/items")).toMatchObject({
      recipe_id: 7,
      amount: 1,
    }),
  );
});

test("cancelling the dialog closes it without creating a recipe", async () => {
  const { fetch } = open();
  await search();

  fireEvent.click(screen.getByRole("option", { name: "New home-made recipe" }));
  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

  expect(screen.queryByRole("dialog")).toBeNull();
  expect(fetch.mock.calls.some(([url]) => url === "/api/v1/recipes")).toBe(
    false,
  );
});
