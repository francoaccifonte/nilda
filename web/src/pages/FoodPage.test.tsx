import { screen, waitFor, within } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TOMATE, type Reply } from "../test-utils";
import FoodPage from "./FoodPage";

afterEach(() => vi.unstubAllGlobals());

function open(reply: Reply) {
  stubApi({ "/foods/1": [reply] });
  return renderWithAuth(<FoodPage />, {
    me: ME,
    path: "/foods/1/",
    route: "/foods/:id/",
  });
}

const value = (nutrient: string) =>
  within(screen.getByRole("row", { name: new RegExp(nutrient) })).getByRole(
    "cell",
  );

test("shows the nutrients per 100 g", async () => {
  open([200, TOMATE]);

  expect(
    await screen.findByRole("heading", { level: 1, name: "Tomate" }),
  ).toBeInTheDocument();
  expect(screen.getByRole("table", { name: "Per 100 g" })).toBeInTheDocument();
  expect(value("Energy")).toHaveTextContent("18");
  expect(value("Protein")).toHaveTextContent("0.9");
  expect(value("Sodium")).toHaveTextContent("5");
});

test("shows unknown nutrients as a dash, not zero", async () => {
  open([200, TOMATE]);

  await screen.findByRole("heading", { name: "Tomate" });
  expect(value("Sugars")).toHaveTextContent("—");
  expect(value("Sugars")).toHaveClass("text-accent");
  expect(value("Energy")).not.toHaveClass("text-accent");
});

test("shows what one of the food's unit weighs", async () => {
  open([
    200,
    { ...TOMATE, portions: [{ id: 9, description: "unidad", grams: 123 }] },
  ]);

  expect(await screen.findByText("1 unidad weighs 123 g")).toBeInTheDocument();
});

test("a weighed food shows no unit", async () => {
  open([200, { ...TOMATE, portions: [] }]);

  await screen.findByRole("heading", { name: "Tomate" });
  expect(screen.queryByText(/weighs/)).not.toBeInTheDocument();
});

test("links back to the search", async () => {
  open([200, TOMATE]);

  expect(
    await screen.findByRole("link", { name: "All foods" }),
  ).toHaveAttribute("href", "/foods/");
});

test("offers to edit a custom food only", async () => {
  open([200, { ...TOMATE, source: "custom" }]);

  expect(await screen.findByRole("link", { name: "Edit" })).toHaveAttribute(
    "href",
    "/foods/1/edit/",
  );
});

test("a curated food offers no edit", async () => {
  open([200, TOMATE]);

  await screen.findByRole("heading", { name: "Tomate" });
  expect(screen.queryByRole("link", { name: "Edit" })).toBeNull();
});

test.each<[string, Reply, string]>([
  ["a missing food", [404, { detail: "Not Found" }], "Not Found"],
  ["a server error", [500], "Something went wrong. Try again."],
  ["a network failure", "offline", "Something went wrong. Try again."],
])("shows only an error for %s", async (_, reply, message) => {
  open(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.queryByRole("table")).toBeNull();
});

test("ends the session when loading finds it expired", async () => {
  const { setMe } = open([401]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
