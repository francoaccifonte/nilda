import { renderHook, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";

import { AuthContext } from "../auth/context";
import { stubApi } from "../test-utils";
import { usePlanDefaults } from "./usePlanDefaults";

afterEach(() => vi.unstubAllGlobals());

const auth = {
  me: null,
  setMe: vi.fn(),
  status: "ready" as const,
  retry: vi.fn(),
};
const wrapper = ({ children }: { children: ReactNode }) => (
  <AuthContext value={auth}>{children}</AuthContext>
);

test("loads each household it is given", async () => {
  const stored = { start_weekday: 0, length_days: 3, meal_types: ["snack"] };
  const fetch = stubApi({ "/households/8/plan-defaults": [[200, stored]] });
  const { result, rerender } = renderHook(usePlanDefaults, {
    wrapper,
    initialProps: 7,
  });

  rerender(8);

  await waitFor(() => expect(result.current.defaults).toEqual(stored));
  expect(fetch).toHaveBeenCalledTimes(2);
});
