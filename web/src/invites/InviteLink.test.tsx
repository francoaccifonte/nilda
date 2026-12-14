import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import { stubApi, type Reply } from "../test-utils";
import InviteLink from "./InviteLink";

afterEach(() => vi.unstubAllGlobals());

const LINK = `${window.location.origin}/accounts/invite/abc/`;

function create(reply: Reply = [201, { token: "abc" }]) {
  stubApi({ "/households/7/invites": [reply] });
  render(<InviteLink householdId={7} />);
  fireEvent.click(screen.getByRole("button", { name: "Create invite link" }));
}

const copy = async () =>
  fireEvent.click(await screen.findByRole("button", { name: "Copy" }));

test("shows the new link and copies it", async () => {
  const writeText = vi.fn(async () => {});
  vi.stubGlobal("navigator", { clipboard: { writeText } });
  create();

  await copy();

  expect(screen.getByLabelText("Invite link")).toHaveValue(LINK);
  await waitFor(() => expect(writeText).toHaveBeenCalledWith(LINK));
  expect(screen.queryByRole("alert")).toBeNull();
});

test("explains a failed copy", async () => {
  vi.stubGlobal("navigator", {});
  create();

  await copy();

  expect(await screen.findByRole("alert")).toHaveTextContent("Couldn't copy");
});

test.each<[string, Reply, string]>([
  ["403", [403, { detail: "Only the owner can invite" }], "Only the owner"],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the error for a %s", async (_, reply, message) => {
  create(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.queryByLabelText("Invite link")).toBeNull();
});
