import { screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TARTA, type Reply } from "../test-utils";
import { useRecipe } from "./useRecipe";

afterEach(() => vi.unstubAllGlobals());

function Probe() {
  const { recipe, error } = useRecipe(4);
  return <p>{error ?? recipe?.name ?? "loading"}</p>;
}

function open(reply: Reply) {
  stubApi({ "/recipes/4": [reply] });
  return renderWithAuth(<Probe />, { me: ME });
}

test("loads the recipe", async () => {
  open([200, TARTA]);

  expect(await screen.findByText("Tarta de papa")).toBeInTheDocument();
});

test("shows the API's error", async () => {
  open([404, { detail: "Not Found" }]);

  expect(await screen.findByText("Not Found")).toBeInTheDocument();
});

test("a lost session logs out", async () => {
  const { setMe } = open([401, { detail: "Unauthorized" }]);

  await vi.waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});

test("a network failure shows the generic error", async () => {
  open("offline");

  expect(await screen.findByText(/Something went wrong/)).toBeInTheDocument();
});
