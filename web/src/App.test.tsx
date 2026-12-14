import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import App from "./App";
import AuthProvider from "./auth/AuthProvider";

const ME = { email: "ana@example.com", household: { id: 1, name: "Casa" } };

afterEach(() => vi.unstubAllGlobals());

/** Stubs the API: path → [status, body]. Anything else is a 204. */
function renderAt(
  path: string,
  responses: Record<string, [number, object]> = {},
) {
  const routes: typeof responses = {
    "/api/v1/auth/me": [401, { detail: "Unauthorized" }],
    ...responses,
  };
  vi.stubGlobal("fetch", async (url: string) => {
    const [status, body] = routes[url] ?? [204];
    return body
      ? Response.json(body, { status })
      : new Response(null, { status });
  });
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

async function submit(button: string, fields: Record<string, string>) {
  await screen.findByRole("button", { name: button });
  for (const [label, value] of Object.entries(fields)) {
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
  }
  fireEvent.click(screen.getByRole("button", { name: button }));
}

const CREDENTIALS = { Email: "ana@example.com", Password: "correct-horse" };
const SIGN_UP = { ...CREDENTIALS, "Household name": "Casa" };

const heading = (name: string) => screen.findByRole("heading", { name });

test("renders the home page inside the base layout for a visitor", async () => {
  renderAt("/");

  expect(screen.getByRole("main")).toContainElement(
    await screen.findByRole("heading", { level: 1 }),
  );
  expect(screen.getByRole("link", { name: "Sign up" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "Log out" })).toBeNull();
});

test("a new visitor signs up and lands on their household dashboard", async () => {
  renderAt("/accounts/signup/", { "/api/v1/auth/signup": [201, ME] });

  await submit("Sign up", SIGN_UP);

  expect(await heading("Casa")).toBeInTheDocument();
  expect(screen.getByText("Nothing here yet.")).toBeInTheDocument();
});

test.each([
  [409, "Email already registered", "Email already registered"],
  [422, "This password is too short.", "This password is too short."],
  [500, "boom", "Something went wrong. Try again."],
])("shows the sign-up error for a %i", async (status, detail, message) => {
  renderAt("/accounts/signup/", {
    "/api/v1/auth/signup": [status, { detail }],
  });

  await submit("Sign up", SIGN_UP);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
});

test("logging in opens the dashboard", async () => {
  renderAt("/accounts/login/", { "/api/v1/auth/login": [200, ME] });

  await submit("Log in", CREDENTIALS);

  expect(await heading("Casa")).toBeInTheDocument();
});

test("a wrong password shows an error", async () => {
  renderAt("/accounts/login/", {
    "/api/v1/auth/login": [401, { detail: "Invalid email or password" }],
  });

  await submit("Log in", CREDENTIALS);

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Invalid email or password",
  );
});

test("a logged-in user is sent from the login page to the dashboard", async () => {
  renderAt("/accounts/login/", { "/api/v1/auth/me": [200, ME] });

  expect(await heading("Casa")).toBeInTheDocument();
});

test("logging out opens the login page", async () => {
  renderAt("/", { "/api/v1/auth/me": [200, ME] });

  fireEvent.click(await screen.findByRole("button", { name: "Log out" }));

  expect(await heading("Log in")).toBeInTheDocument();
});

test("an unknown URL redirects to the home page", async () => {
  renderAt("/foo");

  expect(await heading("Plan your household's meals")).toBeInTheDocument();
});

test("a failed session check offers a retry", async () => {
  renderAt("/", { "/api/v1/auth/me": [500, {}] });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
  expect(screen.getByRole("button", { name: "Retry" })).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: "Sign up" })).toBeNull();
});
