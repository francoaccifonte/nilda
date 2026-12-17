import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import SettingsPage from "./SettingsPage";

afterEach(() => vi.unstubAllGlobals());

const PLAN_DEFAULTS: Reply[] = [
  [200, { start_weekday: 6, length_days: 7, meal_types: ["lunch"] }],
];

function saveSpanish(reply: Reply) {
  const fetch = stubApi({ "/auth/me": [reply] });
  const reload = vi.fn();
  vi.stubGlobal("location", { reload });
  // Without an active household, the language is all there is to save.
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
  stubApi({
    "/households/1": [[200, { id: 1, name: "Casa", time_zone: "UTC" }]],
    "/time-zones": [[200, ["UTC"]]],
    "/households/1/plan-defaults": [[404, { detail: "Not Found" }]],
  });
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

test("edits the active household", async () => {
  stubApi({
    "/households/1": [[200, { id: 1, name: "Casa", time_zone: "UTC" }]],
    "/time-zones": [[200, ["UTC"]]],
    "/households/1/plan-defaults": PLAN_DEFAULTS,
  });
  renderWithAuth(<SettingsPage />, { me: ME });

  expect(
    await screen.findByRole("form", { name: "Household" }),
  ).toBeInTheDocument();
});

test("keeps the language setting when the household fails to load", async () => {
  stubApi({
    "/households/1": [[500]],
    "/time-zones": [[500]],
    "/households/1/plan-defaults": PLAN_DEFAULTS,
  });
  renderWithAuth(<SettingsPage />, { me: ME });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("offers no household settings without an active household", () => {
  const fetch = stubApi();
  renderWithAuth(<SettingsPage />, { me: { ...ME, household: null } });

  expect(screen.queryByRole("form")).toBeNull();
  expect(fetch).not.toHaveBeenCalled();
});
