import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import SettingsPage from "./SettingsPage";

afterEach(() => vi.unstubAllGlobals());

function saveSpanish(reply: Reply) {
  const fetch = stubApi({ "/auth/me": [reply] });
  const reload = vi.fn();
  vi.stubGlobal("location", { reload });
  renderWithAuth(<SettingsPage />, { me: ME });
  fireEvent.click(screen.getByRole("button", { name: "Español" }));
  fireEvent.click(screen.getByRole("button", { name: "Save" }));
  return { fetch, reload };
}

test("saves the chosen language and reloads the page", async () => {
  const { fetch, reload } = saveSpanish([200, { ...ME, language: "es-AR" }]);

  await waitFor(() => expect(reload).toHaveBeenCalled());
  expect(fetch.mock.calls[0][1]!.method).toBe("PATCH");
  expect(JSON.parse(fetch.mock.calls[0][1]!.body as string)).toEqual({
    language: "es-AR",
  });
});

test.each<[string, Reply]>([
  ["401", [401]],
  ["500", [500]],
  ["network failure", "offline"],
])("shows an error and does not reload on a %s", async (_, reply) => {
  const { reload } = saveSpanish(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
  expect(reload).not.toHaveBeenCalled();
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});
