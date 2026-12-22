import { screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TOMATE, type Reply } from "../test-utils";
import { useFood } from "./useFood";

afterEach(() => vi.unstubAllGlobals());

function Probe() {
  const { food, error } = useFood(1);
  return <p>{food?.name ?? error ?? "loading"}</p>;
}

function open(reply: Reply) {
  stubApi({ "/foods/1": [reply] });
  return renderWithAuth(<Probe />, { me: ME });
}

test("returns the food", async () => {
  open([200, TOMATE]);

  expect(await screen.findByText("Tomate")).toBeInTheDocument();
});

test.each<[string, Reply, string]>([
  ["a missing food", [404, { detail: "Not Found" }], "Not Found"],
  ["a server error", [500], "Something went wrong. Try again."],
  ["a network failure", "offline", "Something went wrong. Try again."],
])("returns an error for %s", async (_, reply, message) => {
  open(reply);

  expect(await screen.findByText(message)).toBeInTheDocument();
});

test("ends the session when it finds it expired", async () => {
  const { setMe } = open([401]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
