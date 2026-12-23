import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TARTA, type Reply } from "../test-utils";
import RecipePage from "./RecipePage";

afterEach(() => vi.unstubAllGlobals());

function open(recipe: Reply, remove: Reply = [204]) {
  const fetch = stubApi({ "/recipes/4": [recipe, remove] });
  const { setMe } = renderWithAuth(<RecipePage />, {
    me: ME,
    path: "/recipes/4/",
    route: "/recipes/:id/",
  });
  return { fetch, setMe };
}

test("shows servings, macros per serving and in total, ingredients and notes", async () => {
  open([200, TARTA]);

  expect(
    await screen.findByRole("heading", { name: "Tarta de papa" }),
  ).toBeInTheDocument();
  expect(screen.getByText("Yields 2 servings")).toBeInTheDocument();
  expect(screen.getByText("Recipe")).toBeInTheDocument();
  expect(screen.getByRole("region", { name: "Per serving" })).toHaveTextContent(
    "Energy133.1kcal",
  );
  expect(screen.getByRole("region", { name: "Total" })).toHaveTextContent(
    "Energy266.1kcal",
  );
  expect(
    screen.getAllByRole("heading", { level: 2 }).map((h) => h.textContent),
  ).toEqual(["Per serving", "Total", "Ingredients", "Notes"]);
  expect(screen.getAllByRole("listitem")).toHaveLength(2);
  expect(screen.getByText(/40 minutos/)).toHaveClass("whitespace-pre-wrap");
  expect(screen.queryByText("Incomplete")).toBeNull();
  expect(screen.getByRole("link", { name: "Edit" })).toHaveAttribute(
    "href",
    "/recipes/4/edit/",
  );
});

test("marks an incomplete recipe", async () => {
  open([200, { ...TARTA, incomplete: true, ingredients: [] }]);

  expect(await screen.findAllByText("Incomplete")).toHaveLength(2);
  expect(screen.getByText("No ingredients yet.")).toBeInTheDocument();
});

test("a deleted recipe says so and can't be edited", async () => {
  open([200, { ...TARTA, deleted: true }]);

  expect(
    await screen.findByText("This recipe was deleted."),
  ).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: "Edit" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Delete recipe" })).toBeNull();
});

test("deleting goes back to the list", async () => {
  const { fetch } = open([200, TARTA]);

  fireEvent.click(await screen.findByRole("button", { name: "Delete recipe" }));

  expect(await screen.findByText("at /recipes/")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/recipes/4",
    expect.objectContaining({ method: "DELETE" }),
  );
});

test("a failed delete shows the API's error", async () => {
  open([200, TARTA], [404, { detail: "Not Found" }]);

  fireEvent.click(await screen.findByRole("button", { name: "Delete recipe" }));

  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
});

test("delete is disabled until the API replies", async () => {
  open([200, TARTA], [404, { detail: "Not Found" }]);
  const button = await screen.findByRole("button", { name: "Delete recipe" });

  fireEvent.click(button);

  expect(button).toBeDisabled();
  await screen.findByRole("alert");
  expect(button).toBeEnabled();
});

test("a delete that can't reach the API shows the generic error", async () => {
  open([200, TARTA], "offline");

  fireEvent.click(await screen.findByRole("button", { name: "Delete recipe" }));

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session on delete logs out", async () => {
  const { setMe } = open([200, TARTA], [401, { detail: "Unauthorized" }]);

  fireEvent.click(await screen.findByRole("button", { name: "Delete recipe" }));

  await vi.waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});

test("shows why the recipe can't load, with a way back", async () => {
  open([404, { detail: "Not Found" }]);

  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
  expect(screen.getByRole("link", { name: "All recipes" })).toBeInTheDocument();
});
