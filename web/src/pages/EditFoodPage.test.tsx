import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TOMATE, type Reply } from "../test-utils";
import EditFoodPage from "./EditFoodPage";

afterEach(() => vi.unstubAllGlobals());

const ALFAJOR = { ...TOMATE, id: 9, name: "Alfajor", source: "custom" };

function open(replies: Reply[]) {
  const fetch = stubApi({ "/foods/9": replies });
  renderWithAuth(<EditFoodPage />, {
    me: ME,
    path: "/foods/9/edit/",
    route: "/foods/:id/edit/",
  });
  return fetch;
}

test("patches the food and opens it", async () => {
  const fetch = open([[200, ALFAJOR]]);

  const name = await screen.findByLabelText("Name");
  expect(
    screen.getByRole("form", { name: "Edit Alfajor" }),
  ).toBeInTheDocument();
  fireEvent.change(name, { target: { value: "Alfajor triple" } });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  expect(await screen.findByText("at /foods/9/")).toBeInTheDocument();
  const [, init] = fetch.mock.calls.find((c) => c[1]?.method === "PATCH")!;
  expect(JSON.parse(init!.body as string).name).toBe("Alfajor triple");
});

test("shows only an error when the food cannot be loaded", async () => {
  open([[404, { detail: "Not Found" }]]);

  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
  expect(screen.queryByRole("form")).toBeNull();
});
