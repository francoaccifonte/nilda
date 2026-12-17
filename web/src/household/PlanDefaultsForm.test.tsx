import { fireEvent, screen, waitFor } from "@testing-library/react";

import { renderWithAuth, stubApi, type Reply } from "../test-utils";
import PlanDefaultsForm from "./PlanDefaultsForm";

afterEach(() => vi.unstubAllGlobals());

const PATH = "/households/7/plan-defaults";
const STORED = {
  start_weekday: 6,
  length_days: 7,
  meal_types: ["lunch", "dinner"],
};

function renderForm(...replies: Reply[]) {
  const fetch = stubApi({ [PATH]: replies });
  const { setMe } = renderWithAuth(
    <PlanDefaultsForm householdId={7} onDirtyChange={vi.fn()} />,
  );
  return { fetch, setMe };
}

const saveButton = () => screen.findByRole("button", { name: "Save" });
const length = () => screen.getByLabelText("Length in days");
const check = (name: string) =>
  fireEvent.click(screen.getByRole("checkbox", { name }));

test("shows the stored defaults", async () => {
  renderForm([200, STORED]);

  await saveButton();

  expect(screen.getByLabelText("Start day")).toHaveValue("6");
  expect(length()).toHaveValue(7);
  expect(screen.getByRole("checkbox", { name: "Lunch" })).toBeChecked();
  expect(screen.getByRole("checkbox", { name: "Snack" })).not.toBeChecked();
});

test("saves the changes and confirms it", async () => {
  const changed = {
    start_weekday: 0,
    length_days: 14,
    meal_types: ["dinner", "snack"],
  };
  const { fetch } = renderForm([200, STORED], [200, changed]);
  const save = await saveButton();

  fireEvent.change(screen.getByLabelText("Start day"), {
    target: { value: "0" },
  });
  fireEvent.change(length(), { target: { value: "14" } });
  check("Lunch");
  check("Snack");
  fireEvent.click(save);

  expect(await screen.findByRole("status")).toHaveTextContent("Saved.");
  expect(fetch.mock.calls[1][1]!.method).toBe("PATCH");
  expect(JSON.parse(fetch.mock.calls[1][1]!.body as string)).toEqual(changed);

  check("Lunch");
  expect(screen.queryByRole("status")).toBeNull();
});

test("requires at least one meal", async () => {
  renderForm([200, STORED]);
  const save = await saveButton();

  check("Lunch");
  check("Dinner");

  expect(save).toBeDisabled();
});

test.each(["", "0", "32"])("does not send a length of '%s'", async (value) => {
  const { fetch } = renderForm([200, STORED]);
  const save = await saveButton();

  fireEvent.change(length(), { target: { value } });
  fireEvent.click(save);

  expect(fetch).toHaveBeenCalledTimes(1);
});

test.each<[string, Reply, string]>([
  ["404", [404, { detail: "Not Found" }], "Not Found"],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the error when loading gets a %s", async (_, reply, message) => {
  renderForm(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.queryByRole("button")).toBeNull();
});

test.each<[string, Reply, string]>([
  ["422", [422, { detail: "length_days: too long" }], "length_days: too long"],
  ["500", [500], "Something went wrong. Try again."],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the error when saving gets a %s", async (_, reply, message) => {
  renderForm([200, STORED], reply);
  const save = await saveButton();

  check("Snack");
  fireEvent.click(save);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.queryByRole("status")).toBeNull();
  expect(save).toBeEnabled();
});

test.each<[string, Reply[]]>([
  ["loading", [[401]]],
  ["saving", [[200, STORED], [401]]],
])("ends the session when it has expired on %s", async (step, replies) => {
  const { setMe } = renderForm(...replies);
  if (step === "saving") {
    const save = await saveButton();
    check("Snack");
    fireEvent.click(save);
  }

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});

test("loads the household once", async () => {
  const { fetch } = renderForm([200, STORED]);

  await saveButton();

  expect(fetch).toHaveBeenCalledTimes(1);
});
