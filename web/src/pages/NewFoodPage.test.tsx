import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TOMATE } from "../test-utils";
import NewFoodPage from "./NewFoodPage";

afterEach(() => vi.unstubAllGlobals());

test("creates the food and opens it", async () => {
  const fetch = stubApi({ "/foods": [[201, { ...TOMATE, id: 9 }]] });
  renderWithAuth(<NewFoodPage />, { me: ME });

  expect(screen.getByRole("form", { name: "New food" })).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText("Name"), {
    target: { value: "Alfajor" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  expect(await screen.findByText("at /foods/9/")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/foods",
    expect.objectContaining({ method: "POST" }),
  );
});
