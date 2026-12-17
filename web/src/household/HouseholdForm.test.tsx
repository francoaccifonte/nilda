import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import HouseholdForm from "./HouseholdForm";

afterEach(() => vi.unstubAllGlobals());

const CASA = { id: 1, name: "Casa", time_zone: "UTC" };
const ZONES: Reply = [200, ["Europe/Madrid", "UTC"]];

function open(household: Reply[], zones: Reply = ZONES) {
  const fetch = stubApi({
    "/households/1": household,
    "/time-zones": [zones],
  });
  const { setMe } = renderWithAuth(
    <HouseholdForm householdId={1} onDirtyChange={vi.fn()} />,
    { me: ME },
  );
  return { fetch, setMe };
}

async function save(reply: Reply) {
  const stubs = open([[200, CASA], reply]);
  fireEvent.change(await screen.findByLabelText("Household name"), {
    target: { value: "Cabin" },
  });
  fireEvent.change(screen.getByLabelText("Time zone"), {
    target: { value: "Europe/Madrid" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));
  return stubs;
}

test("shows the stored name and time zone", async () => {
  open([[200, CASA]]);

  expect(await screen.findByLabelText("Household name")).toHaveValue("Casa");
  expect(screen.getByLabelText("Time zone")).toHaveValue("UTC");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("saves the changes and renames the household everywhere", async () => {
  const stored = { id: 1, name: "Cabin", time_zone: "Europe/Madrid" };
  const { fetch, setMe } = await save([200, stored]);

  expect(await screen.findByRole("status")).toHaveTextContent("Saved.");
  const [, init] = fetch.mock.calls.find((c) => c[1]?.method === "PATCH")!;
  expect(JSON.parse(init!.body as string)).toEqual({
    name: "Cabin",
    time_zone: "Europe/Madrid",
  });
  const renamed = { ...ME.household, name: "Cabin" };
  expect(setMe).toHaveBeenCalledWith({
    ...ME,
    household: renamed,
    households: [renamed],
  });
});

test("sends only what changed", async () => {
  const { fetch } = open([[200, CASA]]);

  fireEvent.change(await screen.findByLabelText("Time zone"), {
    target: { value: "Europe/Madrid" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  const [, init] = fetch.mock.calls.find((c) => c[1]?.method === "PATCH")!;
  expect(JSON.parse(init!.body as string)).toEqual({
    time_zone: "Europe/Madrid",
  });
});

test.each<[string, Reply, string]>([
  ["422", [422, { detail: "Unknown time zone" }], "Unknown time zone"],
  ["500", [500], "Something went wrong. Try again."],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows an error when saving gets a %s", async (_, reply, message) => {
  const { setMe } = await save(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("ends the session when saving finds it expired", async () => {
  const { setMe } = await save([401]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});

test.each<[string, Reply, Reply, string]>([
  ["a missing household", [404, { detail: "Not Found" }], ZONES, "Not Found"],
  ["no time zones", [200, CASA], [500], "Something went wrong. Try again."],
  ["a network failure", "offline", ZONES, "Something went wrong. Try again."],
])("shows only an error for %s", async (_, household, zones, message) => {
  open([household], zones);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.queryByRole("button")).toBeNull();
});

test("ends the session when loading finds it expired", async () => {
  const { setMe } = open([[401]]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
