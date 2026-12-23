import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import HouseholdPickerPage from "./HouseholdPickerPage";

afterEach(() => vi.unstubAllGlobals());

const CABIN = { id: 2, name: "Cabin", role: "member", time_zone: "UTC" };
const BOTH = { ...ME, household: null, households: [...ME.households, CABIN] };

function pickCabin(reply: Reply) {
  const fetch = stubApi({ "/households/2/select": [reply] });
  const { setMe } = renderWithAuth(<HouseholdPickerPage />, { me: BOTH });
  fireEvent.click(screen.getByRole("button", { name: "Cabin" }));
  return { fetch, setMe };
}

test("lists every household", () => {
  renderWithAuth(<HouseholdPickerPage />, { me: BOTH });

  expect(
    screen.getByRole("heading", { level: 1, name: "Choose a household" }),
  ).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Casa" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Cabin" })).toBeInTheDocument();
});

test("selecting one opens it", async () => {
  const selected = { ...BOTH, household: CABIN };
  const { setMe } = pickCabin([200, selected]);

  expect(await screen.findByText("at /")).toBeInTheDocument();
  expect(setMe).toHaveBeenCalledWith(selected);
});

test.each<[string, Reply, string]>([
  ["404", [404, { detail: "Not Found" }], "Not Found"],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the error for a %s", async (_, reply, message) => {
  const { setMe } = pickCabin(reply);

  await waitFor(() =>
    expect(screen.getByRole("alert")).toHaveTextContent(message),
  );
  expect(setMe).not.toHaveBeenCalled();
});
