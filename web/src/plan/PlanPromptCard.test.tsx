import { screen } from "@testing-library/react";

import { renderWithAuth, stubApi, WINDOW, type Reply } from "../test-utils";
import PlanPromptCard from "./PlanPromptCard";

afterEach(() => vi.unstubAllGlobals());

function show(reply: Reply) {
  stubApi({ "/planned-meals/current-window": [reply] });
  return renderWithAuth(<PlanPromptCard />);
}

test("links to the current window while it has empty slots", async () => {
  show([200, WINDOW]);

  expect(
    await screen.findByRole("heading", { name: "Plan this week" }),
  ).toBeInTheDocument();
  expect(screen.getByText("14 meals still to plan.")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Plan the meals" })).toHaveAttribute(
    "href",
    "/plan/?from=2026-12-27&to=2027-01-02",
  );
});

test("shows nothing once every slot has a meal", async () => {
  const fetch = stubApi({
    "/planned-meals/current-window": [[200, { ...WINDOW, empty: 0 }]],
  });
  renderWithAuth(<PlanPromptCard />);

  await vi.waitFor(() => expect(fetch).toHaveBeenCalled());
  await new Promise((settled) => setTimeout(settled, 0));
  expect(screen.queryByRole("heading")).toBeNull();
});

test("shows the API's error as is", async () => {
  show([422, { detail: "No active household." }]);

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "No active household.",
  );
});

test("shows a generic error when offline", async () => {
  show("offline");

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session signs out", async () => {
  const { setMe } = show([401]);

  await vi.waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
