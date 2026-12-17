import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import SettingsPage from "./SettingsPage";

afterEach(() => vi.unstubAllGlobals());

function saveSpanish(reply: Reply) {
  const fetch = stubApi({ "/auth/me": [reply] });
  const reload = vi.fn();
  vi.stubGlobal("location", { reload });
  // Without an active household there are no household sections.
  const me = { ...ME, household: null };
  const { setMe } = renderWithAuth(<SettingsPage />, { me });
  fireEvent.click(screen.getByRole("button", { name: "Español" }));
  fireEvent.click(screen.getByRole("button", { name: "Save" }));
  return { fetch, reload, setMe };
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

test("ends the session when it has expired", async () => {
  const { reload, setMe } = saveSpanish([401]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
  expect(reload).not.toHaveBeenCalled();
});

test("has the plan defaults of the active household", async () => {
  stubApi({ "/households/1/plan-defaults": [[404, { detail: "Not Found" }]] });
  renderWithAuth(<SettingsPage />, { me: ME });

  expect(
    screen.getByRole("heading", { name: "Plan defaults" }),
  ).toBeInTheDocument();
  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
});

test("has no plan defaults without an active household", () => {
  renderWithAuth(<SettingsPage />, { me: { ...ME, household: null } });

  expect(screen.queryByRole("heading", { name: "Plan defaults" })).toBeNull();
});
