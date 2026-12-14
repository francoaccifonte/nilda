import { fireEvent, screen, waitFor } from "@testing-library/react";

import type { Me } from "../api/auth";
import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import InvitePage from "./InvitePage";

afterEach(() => vi.unstubAllGlobals());

const INVITE: Reply = [200, { household_name: "Casa" }];

function open(replies: Record<string, Reply[]> = {}, me: Me | null = null) {
  const fetch = stubApi({ "/invites/abc": [INVITE], ...replies });
  const { setMe } = renderWithAuth(<InvitePage />, {
    me,
    path: "/invite/abc",
    route: "/invite/:token",
  });
  return { fetch, setMe };
}

const type = (label: string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } });

const click = (name: string) =>
  fireEvent.click(screen.getByRole("button", { name }));

const shown = () => screen.findByRole("heading", { name: "Join Casa" });

async function signUp() {
  await shown();
  type("Email", "bob@example.com");
  type("Password", "correct-horse");
  type("Confirm password", "correct-horse");
  click("Sign up");
}

async function logIn() {
  await shown();
  click("I already have an account");
  type("Email", "bob@example.com");
  type("Password", "correct-horse");
  click("Log in");
}

test.each<[string, Reply, string]>([
  ["a dead link", [404, { detail: "invalid or has expired" }], "expired"],
  ["a network failure", "offline", "Something went wrong. Try again."],
])("%s shows only the error", async (_, reply, message) => {
  open({ "/invites/abc": [reply] });

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.queryByRole("button")).toBeNull();
});

test("a visitor signs up and joins", async () => {
  const { fetch, setMe } = open({ "/invites/abc/signup": [[201, ME]] });

  await signUp();

  expect(await screen.findByText("at /")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/invites/abc/signup",
    expect.objectContaining({
      body: JSON.stringify({
        email: "bob@example.com",
        password: "correct-horse",
        language: "en",
      }),
    }),
  );
  expect(setMe).toHaveBeenCalledWith(ME);
});

test.each<[string, Reply, string]>([
  ["404", [404, { detail: "has expired" }], "has expired"],
  ["409", [409, { detail: "Email already registered" }], "already registered"],
  ["422", [422, { detail: "too short" }], "too short"],
  ["500", [500], "Something went wrong. Try again."],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the sign-up error for a %s", async (_, reply, message) => {
  const { setMe } = open({ "/invites/abc/signup": [reply] });

  await signUp();

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
});

test("an existing user logs in and joins", async () => {
  const joined = { ...ME, email: "bob@example.com" };
  const { setMe } = open({
    "/auth/login": [[200, ME]],
    "/invites/abc/accept": [[200, joined]],
  });

  await logIn();

  expect(await screen.findByText("at /")).toBeInTheDocument();
  expect(setMe).toHaveBeenCalledExactlyOnceWith(joined);
});

test.each<[string, Reply, string]>([
  ["401", [401, { detail: "Invalid email or password" }], "Invalid email"],
  ["500", [500], "Something went wrong. Try again."],
])("shows the log-in error for a %s", async (_, reply, message) => {
  const { fetch, setMe } = open({ "/auth/login": [reply] });

  await logIn();

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
  expect(fetch).not.toHaveBeenCalledWith(
    "/api/v1/invites/abc/accept",
    expect.anything(),
  );
});

test("keeps the session when joining fails after logging in", async () => {
  const { setMe } = open({
    "/auth/login": [[200, ME]],
    "/invites/abc/accept": [[409, { detail: "already a member" }]],
  });

  await logIn();

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(ME));
});

test("a logged-in user joins with one click", async () => {
  const { setMe } = open({ "/invites/abc/accept": [[200, ME]] }, ME);

  await shown();
  click("Join household");

  expect(await screen.findByText("at /")).toBeInTheDocument();
  expect(setMe).toHaveBeenCalledWith(ME);
});

test.each<[string, Reply, string]>([
  ["409", [409, { detail: "already a member" }], "already a member"],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the join error for a %s", async (_, reply, message) => {
  const { setMe } = open({ "/invites/abc/accept": [reply] }, ME);

  await shown();
  click("Join household");

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
});

test("disables sign-up while the passwords differ, but not log-in", async () => {
  open();
  await shown();

  type("Password", "correct-horse");
  expect(screen.getByRole("button", { name: "Sign up" })).toBeDisabled();

  click("I already have an account");
  expect(screen.getByRole("button", { name: "Log in" })).toBeEnabled();
});
