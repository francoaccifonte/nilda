import { act, renderHook, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";

import { AuthContext } from "../auth/context";
import { logDay, ME, stubApi, type Reply } from "../test-utils";
import { useDay } from "./useDay";

afterEach(() => vi.unstubAllGlobals());

const DAY = logDay();

function load(replies: Reply[], date = "2026-12-21") {
  stubApi({ [`/log/${date}`]: replies });
  const setMe = vi.fn();
  const wrapper = ({ children }: { children: ReactNode }) => (
    <AuthContext value={{ me: ME, setMe, status: "ready", retry: vi.fn() }}>
      {children}
    </AuthContext>
  );
  const hook = renderHook(({ date }) => useDay(date), {
    wrapper,
    initialProps: { date },
  });
  return { ...hook, setMe };
}

const answer = (status: number, data: unknown) =>
  Promise.resolve({ status, data });

test("loads the day", async () => {
  const { result } = load([[200, DAY]]);

  await waitFor(() => expect(result.current.day).toEqual(DAY));
  expect(result.current.error).toBeNull();
});

test("hides a day that isn't the date asked for", async () => {
  const { result, rerender } = load([[200, DAY]]);
  await waitFor(() => expect(result.current.day).toEqual(DAY));

  rerender({ date: "2026-12-22" });

  expect(result.current.day).toBeNull();
});

test.each<[string, Reply, string]>([
  ["422", [422, { detail: "day: Input should be a valid date" }], "day: Input"],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows an error when loading gets a %s", async (_, reply, message) => {
  const { result } = load([reply]);

  await waitFor(() => expect(result.current.error).toContain(message));
});

test("ends the session when it expired", async () => {
  const { setMe } = load([[401]]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});

test("apply shows the day a mutation answers with", async () => {
  const { result } = load([[200, DAY]]);
  const changed = { ...DAY, totals: { ...DAY.totals, kcal: 1 } };
  await waitFor(() => expect(result.current.day).toEqual(DAY));

  let applied = false;
  await act(async () => {
    applied = await result.current.apply(answer(200, changed));
  });

  expect(applied).toBe(true);
  expect(result.current.day).toEqual(changed);
});

test("apply keeps the day and shows the error of a failed mutation", async () => {
  const { result } = load([[200, DAY]]);
  await waitFor(() => expect(result.current.day).toEqual(DAY));

  let applied = true;
  await act(async () => {
    applied = await result.current.apply(
      answer(422, { detail: "Amount must be more than 0" }),
    );
  });
  expect(applied).toBe(false);
  expect(result.current.error).toBe("Amount must be more than 0");
  expect(result.current.day).toEqual(DAY);

  await act(async () => {
    applied = await result.current.apply(Promise.reject(new TypeError()));
  });
  expect(applied).toBe(false);
  expect(result.current.error).toBe("Something went wrong. Try again.");
});

test("apply ends the session when it expired", async () => {
  const { result, setMe } = load([[200, DAY]]);

  await act(() => result.current.apply(answer(401, null)));

  expect(setMe).toHaveBeenCalledWith(null);
});

test("apply is pending until its mutation answers", async () => {
  const { result } = load([[200, DAY]]);
  await waitFor(() => expect(result.current.day).toEqual(DAY));
  let answerIt = () => {};
  const request = new Promise<{ status: number; data: unknown }>((resolve) => {
    answerIt = () => resolve({ status: 200, data: DAY });
  });

  let applying: Promise<boolean> = Promise.resolve(true);
  act(() => {
    applying = result.current.apply(request);
  });
  expect(result.current.pending).toBe(true);

  await act(async () => {
    answerIt();
    await applying;
  });
  expect(result.current.pending).toBe(false);
});
