import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import FoodsPage from "./FoodsPage";

afterEach(() => vi.unstubAllGlobals());

const PECHUGA = { id: 3, name: "Pechuga de pollo, cruda" };

function open(replies: Record<string, Reply[]> = {}, path = "/foods/") {
  const fetch = stubApi(replies);
  const { setMe } = renderWithAuth(<FoodsPage />, {
    me: ME,
    path,
    route: "/foods/",
  });
  return { fetch, setMe };
}

function search(text: string) {
  fireEvent.change(screen.getByLabelText("Search foods"), {
    target: { value: text },
  });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));
}

test("lists the foods matching the search, linked to their page", async () => {
  open({ "/foods?q=pechuga": [[200, [PECHUGA]]] });

  search("pechuga");

  const link = await screen.findByRole("link", { name: PECHUGA.name });
  expect(link).toHaveAttribute("href", "/foods/3/");
});

test("links to the new food form", () => {
  open();

  expect(screen.getByLabelText("Search foods")).toHaveAttribute(
    "placeholder",
    "Rice, banana, milk…",
  );
  expect(screen.getByRole("link", { name: "New food" })).toHaveAttribute(
    "href",
    "/foods/new/",
  );
});

test("says so when nothing matches", async () => {
  open({ "/foods?q=xyz": [[200, []]] });

  search("xyz");

  expect(await screen.findByText("No foods found.")).toBeInTheDocument();
});

test("searches the query of the URL on arrival", async () => {
  open({ "/foods?q=pechuga": [[200, [PECHUGA]]] }, "/foods/?q=pechuga");

  expect(
    await screen.findByRole("link", { name: PECHUGA.name }),
  ).toBeInTheDocument();
  expect(screen.getByLabelText("Search foods")).toHaveValue("pechuga");
});

test("a blank search asks the API nothing", () => {
  const { fetch } = open();

  search("   ");

  expect(fetch).not.toHaveBeenCalled();
  expect(screen.queryByRole("list")).toBeNull();
});

test.each<[string, Reply, string]>([
  ["500", [500], "Something went wrong. Try again."],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows an error when searching gets a %s", async (_, reply, message) => {
  open({ "/foods?q=pechuga": [reply] });

  search("pechuga");

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
});

test("ends the session when searching finds it expired", async () => {
  const { setMe } = open({ "/foods?q=pechuga": [[401]] });

  search("pechuga");

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
