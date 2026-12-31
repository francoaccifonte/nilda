import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import RecipesPage from "./RecipesPage";

afterEach(() => vi.unstubAllGlobals());

const TARTA = { id: 4, name: "Tarta de papa", incomplete: false };
const GUISO = { id: 5, name: "Guiso", incomplete: true };

function open(replies: Record<string, Reply[]> = {}, path = "/recipes/") {
  const fetch = stubApi(replies);
  const { setMe } = renderWithAuth(<RecipesPage />, {
    me: ME,
    path,
    route: "/recipes/",
  });
  return { fetch, setMe };
}

test("lists every recipe, linked, with incomplete ones marked", async () => {
  open({ "/recipes?q=": [[200, [GUISO, TARTA]]] });

  const link = await screen.findByRole("link", { name: "Guiso Incomplete" });
  expect(link).toHaveAttribute("href", "/recipes/5/");
  const [guiso, tarta] = screen.getAllByRole("listitem");
  expect(guiso).toHaveTextContent("Incomplete");
  expect(tarta).not.toHaveTextContent("Incomplete");
  expect(
    screen.getByText("The household cookbook · 2 recipes"),
  ).toBeInTheDocument();
  expect(screen.getByRole("heading", { level: 2, name: "G" })).toBeVisible();
});

test("the search field hints at what to search", () => {
  open();

  expect(screen.getByLabelText("Search recipes")).toHaveAttribute(
    "placeholder",
    "Lentils, empanadas, flan…",
  );
});

test("searches by name", async () => {
  open({
    "/recipes?q=": [[200, [GUISO, TARTA]]],
    "/recipes?q=tarta": [[200, [TARTA]]],
  });
  await screen.findByRole("link", { name: "Guiso Incomplete" });

  fireEvent.change(screen.getByLabelText("Search recipes"), {
    target: { value: "tarta" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  await waitFor(() =>
    expect(screen.queryByRole("link", { name: "Guiso Incomplete" })).toBeNull(),
  );
  expect(
    screen.getByRole("link", { name: "Tarta de papa" }),
  ).toBeInTheDocument();
});

test("counts the household's recipes, not the search's", async () => {
  const { fetch } = open({
    "/recipes?q=": [[200, [GUISO, TARTA]]],
    "/recipes?q=tarta": [[200, [TARTA]]],
  });
  await screen.findByText("The household cookbook · 2 recipes");

  fireEvent.change(screen.getByLabelText("Search recipes"), {
    target: { value: "tarta" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  await waitFor(() =>
    expect(screen.queryByRole("link", { name: "Guiso Incomplete" })).toBeNull(),
  );
  expect(
    screen.getByText("The household cookbook · 2 recipes"),
  ).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledTimes(2);
});

test("a failed count leaves the eyebrow out", async () => {
  open(
    {
      "/recipes?q=tarta": [[200, [TARTA]]],
      "/recipes?q=": ["offline"],
    },
    "/recipes/?q=tarta",
  );

  expect(
    await screen.findByRole("link", { name: "Tarta de papa" }),
  ).toBeInTheDocument();
  expect(screen.queryByText(/The household cookbook/)).toBeNull();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("filters the incomplete ones", async () => {
  const { fetch } = open({ "/recipes?q=&incomplete=true": [[200, [GUISO]]] });

  fireEvent.click(screen.getByLabelText("Incomplete only"));

  expect(
    await screen.findByRole("link", { name: "Guiso Incomplete" }),
  ).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/recipes?q=&incomplete=true",
    expect.anything(),
  );
});

test("keeps the filters from the URL", async () => {
  const { fetch } = open(
    {
      "/recipes?q=tarta&incomplete=true": [[200, []]],
      "/recipes?q=": [[200, [GUISO, TARTA]]],
    },
    "/recipes/?q=tarta&incomplete=1",
  );

  expect(await screen.findByText("No recipes found.")).toBeInTheDocument();
  expect(
    await screen.findByText("The household cookbook · 2 recipes"),
  ).toBeInTheDocument();
  expect(screen.getByLabelText("Search recipes")).toHaveValue("tarta");
  expect(screen.getByLabelText("Incomplete only")).toBeChecked();
  expect(fetch).toHaveBeenCalledTimes(2);
});

test("links to the new recipe form", () => {
  open();

  expect(screen.getByRole("link", { name: "New recipe" })).toHaveAttribute(
    "href",
    "/recipes/new/",
  );
});

test("shows the API's error", async () => {
  open({ "/recipes?q=": [[403, { detail: "Choose a household first" }]] });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Choose a household first",
  );
  expect(screen.queryByRole("list")).toBeNull();
  expect(screen.queryByText(/The household cookbook/)).toBeNull();
});

test("a network failure shows the generic error", async () => {
  open({ "/recipes?q=": ["offline"] });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session logs out", async () => {
  const { setMe } = open({
    "/recipes?q=": [[401, { detail: "Unauthorized" }]],
  });

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
