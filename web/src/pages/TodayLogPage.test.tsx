import { screen } from "@testing-library/react";

import { ME, renderWithAuth } from "../test-utils";
import TodayLogPage from "./TodayLogPage";

afterEach(() => vi.useRealTimers());

test("opens today's log in the household's time zone", () => {
  // Still the 21st in Buenos Aires, the 22nd in UTC.
  vi.useFakeTimers({ toFake: ["Date"], now: new Date("2026-12-22T02:30:00Z") });

  renderWithAuth(<TodayLogPage />, { me: ME });

  expect(screen.getByText("at /log/2026-12-21/")).toBeInTheDocument();
});

test("sends a member who hasn't picked a household home", () => {
  renderWithAuth(<TodayLogPage />, { me: { ...ME, household: null } });

  expect(screen.getByText("at /")).toBeInTheDocument();
});
