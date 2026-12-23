import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import SettingsPage from "./SettingsPage";

afterEach(() => vi.unstubAllGlobals());

function open(household: Reply = [200, { name: "Casa", time_zone: "UTC" }]) {
  const fetch = stubApi({
    "/households/1": [household],
    "/time-zones": [[200, ["UTC"]]],
    "/households/1/plan-defaults": [
      [200, { start_weekday: 6, length_days: 7, meal_types: ["lunch"] }],
    ],
  });
  renderWithAuth(<SettingsPage />, { me: ME });
  return fetch;
}

const tab = (name: string) => screen.getByRole("tab", { name });
const form = (name: string) => screen.findByRole("form", { name });

test("shows one group of settings at a time", async () => {
  open();

  expect(await form("Account")).toBeInTheDocument();
  expect(
    screen.getByRole("heading", { level: 1, name: "Settings" }),
  ).toBeInTheDocument();
  fireEvent.click(tab("Household"));
  expect(await form("Household")).toBeInTheDocument();
  fireEvent.click(tab("Plan defaults"));

  expect(await form("Plan defaults")).toBeInTheDocument();
  expect(screen.getAllByRole("form")).toHaveLength(1);
  expect(screen.getAllByRole("button", { name: "Save" })).toHaveLength(1);
});

test("locks the tabs until changes are discarded", async () => {
  open();
  fireEvent.click(tab("Household"));
  const name = await screen.findByLabelText("Household name");

  fireEvent.change(name, { target: { value: "Cabin" } });
  fireEvent.click(tab("Account"));

  expect(tab("Account")).toHaveAccessibleDescription(
    "Save or discard your changes first.",
  );
  expect(name).toBeInTheDocument();

  fireEvent.click(screen.getByRole("button", { name: "Discard changes" }));
  expect(name).toHaveValue("Casa");
  fireEvent.click(tab("Account"));
  expect(await form("Account")).toBeInTheDocument();
});

test("leaves the other tabs open when a group fails to load", async () => {
  open([500]);
  fireEvent.click(tab("Household"));

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
  fireEvent.click(tab("Account"));
  expect(await form("Account")).toBeInTheDocument();
});

test("offers no household settings without an active household", () => {
  const fetch = stubApi();
  renderWithAuth(<SettingsPage />, { me: { ...ME, household: null } });

  expect(screen.getAllByRole("tab")).toHaveLength(1);
  expect(fetch).not.toHaveBeenCalled();
});
