import { fireEvent, screen, waitFor } from "@testing-library/react";

import {
  ME,
  renderWithAuth,
  stubApi,
  TARTA,
  TOMATE,
  type Reply,
} from "../test-utils";
import EditRecipePage from "./EditRecipePage";

afterEach(() => vi.unstubAllGlobals());

function open(reply: Reply) {
  const fetch = stubApi({
    "/recipes/4": [reply, [200, TARTA]],
    "/foods/1": [[200, TOMATE]],
    "/foods/3": [[200, { ...TOMATE, id: 3, portions: [] }]],
  });
  renderWithAuth(<EditRecipePage />, {
    me: ME,
    path: "/recipes/4/edit/",
    route: "/recipes/:id/edit/",
  });
  return fetch;
}

test("saves the edited recipe and opens it", async () => {
  const fetch = open([200, TARTA]);
  expect(
    await screen.findByRole("heading", { name: "Edit Tarta de papa" }),
  ).toBeInTheDocument();
  const save = screen.getByRole("button", { name: "Save" });
  await waitFor(() => expect(save).toBeEnabled());

  fireEvent.change(screen.getByLabelText("Servings"), {
    target: { value: "4" },
  });
  fireEvent.click(save);

  expect(await screen.findByText("at /recipes/4/")).toBeInTheDocument();
  const patch = fetch.mock.calls.find(([, init]) => init?.method === "PATCH")!;
  expect(JSON.parse(patch[1]!.body as string)).toMatchObject({ servings: 4 });
});

test("shows why the recipe can't load", async () => {
  open([404, { detail: "Not Found" }]);

  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
});
