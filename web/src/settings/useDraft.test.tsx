import { act, renderHook, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";

import { AuthContext } from "../auth/context";
import { useDraft } from "./useDraft";

const setMe = vi.fn();
const auth = { me: null, setMe, status: "ready" as const, retry: vi.fn() };
const wrapper = ({ children }: { children: ReactNode }) => (
  <AuthContext value={auth}>{children}</AuthContext>
);

type Values = { name: string; meals: string[] };
const STORED: Values = { name: "Casa", meals: ["lunch", "dinner"] };

function renderDraft(status = 200, data: unknown = STORED) {
  const save = vi.fn(async (changes: Partial<Values>) => {
    void changes;
    return { status, data };
  });
  const onSaved = vi.fn();
  const onDirtyChange = vi.fn();
  const { result } = renderHook(
    () => useDraft({ initial: STORED, save, onSaved, onDirtyChange }),
    { wrapper },
  );
  return { result, save, onSaved, onDirtyChange };
}

test("is dirty only while the values differ", () => {
  const { result, onDirtyChange } = renderDraft();

  act(() => result.current.change({ meals: ["dinner", "lunch"] }));
  expect(result.current.dirty).toBe(false);
  act(() => result.current.change({ name: "Cabin" }));
  expect(onDirtyChange).toHaveBeenLastCalledWith(true);
  act(() => result.current.discard());

  expect(result.current.draft).toEqual(STORED);
  expect(onDirtyChange).toHaveBeenLastCalledWith(false);
});

test("sends only the edited fields and takes the answer", async () => {
  const answer = { name: "Cabin", meals: ["snack"] };
  const { result, save, onSaved } = renderDraft(200, answer);

  act(() => result.current.change({ name: "Cabin" }));
  await act(() => result.current.save());

  expect(save.mock.calls[0][0]).toEqual({ name: "Cabin" });
  expect(result.current.draft).toEqual(answer);
  expect(result.current.dirty).toBe(false);
  expect(result.current.saved).toBe(true);
  expect(onSaved).toHaveBeenCalledWith(answer);
});

test("keeps the edits when saving fails", async () => {
  const { result, onSaved } = renderDraft(422, { detail: "Nope" });

  act(() => result.current.change({ name: "Cabin" }));
  await act(() => result.current.save());

  expect(result.current.error).toBe("Nope");
  expect(result.current.dirty).toBe(true);
  expect(result.current.saved).toBe(false);
  expect(onSaved).not.toHaveBeenCalled();
});

test("reports a failed load", async () => {
  const load = () => Promise.reject(new TypeError("offline"));
  const { result } = renderHook(
    () => useDraft({ load, save: vi.fn(), onDirtyChange: vi.fn() }),
    { wrapper },
  );

  await waitFor(() =>
    expect(result.current.error).toBe("Something went wrong. Try again."),
  );
  expect(result.current.draft).toBeNull();
});
