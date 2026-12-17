import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import AccountForm from "./AccountForm";

afterEach(() => vi.unstubAllGlobals());

function saveSpanish(reply: Reply) {
  const fetch = stubApi({ "/auth/me": [reply] });
  const { setMe } = renderWithAuth(<AccountForm onDirtyChange={vi.fn()} />, {
    me: ME,
  });
  fireEvent.click(screen.getByRole("button", { name: "Español" }));
  fireEvent.click(screen.getByRole("button", { name: "Save" }));
  return { fetch, setMe };
}

test("saves the chosen language and applies it", async () => {
  const user = { ...ME, language: "es-AR" };
  const { fetch, setMe } = saveSpanish([200, user]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(user));
  expect(fetch.mock.calls[0][1]!.method).toBe("PATCH");
  expect(JSON.parse(fetch.mock.calls[0][1]!.body as string)).toEqual({
    language: "es-AR",
  });
});

test.each<[string, Reply]>([
  ["500", [500]],
  ["network failure", "offline"],
])("shows an error on a %s", async (_, reply) => {
  const { setMe } = saveSpanish(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
  expect(setMe).not.toHaveBeenCalled();
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("ends the session when it has expired", async () => {
  const { setMe } = saveSpanish([401]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
