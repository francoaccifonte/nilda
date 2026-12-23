import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TARTA } from "../test-utils";
import NewRecipePage from "./NewRecipePage";

afterEach(() => vi.unstubAllGlobals());

test("creates the recipe and opens it", async () => {
  const fetch = stubApi({ "/recipes": [[201, TARTA]] });
  renderWithAuth(<NewRecipePage />, { me: ME });

  fireEvent.change(screen.getByLabelText("Name"), {
    target: { value: "Tarta de papa" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  expect(await screen.findByText("at /recipes/4/")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/recipes",
    expect.objectContaining({ method: "POST" }),
  );
});

test("cancel goes back to the list", () => {
  stubApi();
  renderWithAuth(<NewRecipePage />, { me: ME });

  expect(
    screen.getByRole("heading", { level: 1, name: "New recipe" }),
  ).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Cancel" })).toHaveAttribute(
    "href",
    "/recipes/",
  );
});
