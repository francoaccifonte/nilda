import { fireEvent, screen, waitFor, within } from "@testing-library/react";

import {
  ARROZ_LINE,
  logDay,
  ME,
  renderWithAuth,
  stubApi,
  type Reply,
} from "../test-utils";
import LogPage from "./LogPage";

afterEach(() => vi.unstubAllGlobals());

const DAY = logDay();

function open(replies: Record<string, Reply[]> = {}) {
  const fetch = stubApi({ "/log/2026-12-21": [[200, DAY]], ...replies });
  renderWithAuth(<LogPage />, {
    me: ME,
    path: "/log/2026-12-21/",
    route: "/log/:date/",
  });
  return fetch;
}

test("shows the day's meals in order, with the day total", async () => {
  open();

  expect(
    await screen.findByRole("heading", { name: "December 21, 2026" }),
  ).toBeInTheDocument();
  expect(screen.getByText("Food log · Monday")).toBeInTheDocument();
  expect(
    screen.getAllByRole("heading", { level: 2 }).map((h) => h.textContent),
  ).toEqual(["Breakfast", "Lunch", "Dinner", "Snack"]);
  expect(
    within(screen.getByRole("region", { name: "Day total" })).getByText("260"),
  ).toBeInTheDocument();
  const lunch = screen.getByRole("region", { name: "Lunch" });
  expect(within(lunch).getByText(ARROZ_LINE.food_name)).toBeInTheDocument();
});

test("links to the previous and next days, and today", async () => {
  open();

  expect(
    await screen.findByRole("link", { name: "Previous day" }),
  ).toHaveAttribute("href", "/log/2026-12-20/");
  expect(screen.getByRole("link", { name: "Next day" })).toHaveAttribute(
    "href",
    "/log/2026-12-22/",
  );
  expect(screen.getByRole("link", { name: "Today" })).toHaveAttribute(
    "href",
    "/log/",
  );
  expect(screen.getByRole("navigation")).toHaveTextContent(
    "← PreviousTodayNext →",
  );
});

test("the day links are locked until a change answers", async () => {
  const fetch = open();
  const previous = await screen.findByRole("link", { name: "Previous day" });
  let answerIt = () => {};
  fetch.mockImplementationOnce(
    () =>
      new Promise((resolve) => {
        answerIt = () => resolve(Response.json(DAY));
      }),
  );

  fireEvent.click(
    screen.getByRole("button", { name: "Delete Arroz blanco, cocido" }),
  );

  await waitFor(() =>
    expect(previous).toHaveAttribute("aria-disabled", "true"),
  );
  fireEvent.click(previous);
  expect(fetch).not.toHaveBeenCalledWith(
    "/api/v1/log/2026-12-20",
    expect.anything(),
  );
  answerIt();
  await waitFor(() =>
    expect(previous).toHaveAttribute("aria-disabled", "false"),
  );
});

test("a deleted line leaves the page without reloading the day", async () => {
  const emptied = logDay();
  emptied.meals[1] = { ...emptied.meals[1], lines: [] };
  const fetch = open({ "/log/items/5": [[200, emptied]] });

  fireEvent.click(
    await screen.findByRole("button", { name: "Delete Arroz blanco, cocido" }),
  );

  await waitFor(() =>
    expect(screen.queryByText(ARROZ_LINE.food_name)).toBeNull(),
  );
  const reads = fetch.mock.calls.filter(([url]) => url.endsWith("12-21"));
  expect(reads).toHaveLength(1);
});

test("a failed change shows its error above the day", async () => {
  open({ "/log/items/5": [[404, { detail: "Not Found" }]] });

  fireEvent.click(
    await screen.findByRole("button", { name: "Delete Arroz blanco, cocido" }),
  );

  expect(await screen.findByRole("alert")).toHaveTextContent("Not Found");
  expect(screen.getByText(ARROZ_LINE.food_name)).toBeInTheDocument();
});

test("shows only an error when the day cannot be loaded", async () => {
  open({ "/log/2026-12-21": [[500]] });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
  expect(screen.queryByRole("navigation")).toBeNull();
});
