import { useCallback, useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { useAuth } from "../auth/context";

type Response = Promise<{ status: number; data: unknown }>;

type Options<T> = {
  initial?: T;
  /** Fetches the stored values when there is no `initial`. Must be stable. */
  load?: () => Response;
  /** Answers with the values as stored; `changes` has only the edited ones. */
  save: (changes: Partial<T>, draft: T) => Response;
  onSaved?: (stored: T) => void;
  onDirtyChange: (dirty: boolean) => void;
};

// Lists here are sets, such as the meals planned.
const key = (value: unknown) =>
  JSON.stringify(Array.isArray(value) ? [...value].sort() : value);

/** Stored values and the unsaved edits to them. */
export function useDraft<T extends object>(options: Options<T>) {
  const { initial = null, load, save: send, onSaved } = options;
  const { onDirtyChange } = options;
  const { setMe } = useAuth();
  const [stored, setStored] = useState<T | null>(initial);
  const [draft, setDraft] = useState<T | null>(initial);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [pending, setPending] = useState(false);

  const changes = Object.fromEntries(
    Object.entries(draft ?? {}).filter(
      ([field, value]) => key(value) !== key(stored![field as keyof T]),
    ),
  ) as Partial<T>;
  const dirty = Object.keys(changes).length > 0;

  useEffect(() => onDirtyChange(dirty), [dirty, onDirtyChange]);

  // Resolves to the stored values the server answered with, if it did.
  const handle = useCallback(
    (request: Response) =>
      request.then(
        ({ status, data }) => {
          if (status === 200) {
            setStored(data as T);
            setDraft(data as T);
            return data as T;
          }
          // The session expired: RequireAuth sends the user to log in.
          if (status === 401) setMe(null);
          else setError(errorDetail(data));
          return null;
        },
        () => {
          setError(GENERIC_ERROR);
          return null;
        },
      ),
    [setMe],
  );

  useEffect(() => {
    if (load) void handle(load());
  }, [handle, load]);

  function change(edits: Partial<T>) {
    setSaved(false);
    setDraft((current) => current && { ...current, ...edits });
  }

  function discard() {
    setError(null);
    setDraft(stored);
  }

  async function save() {
    setError(null);
    setSaved(false);
    setPending(true);
    const result = await handle(send(changes, draft!));
    setSaved(result !== null);
    setPending(false);
    if (result) onSaved?.(result);
  }

  return { draft, dirty, change, discard, save, error, saved, pending };
}
