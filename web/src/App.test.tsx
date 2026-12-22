import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import App from "./App";
import AuthProvider from "./auth/AuthProvider";
import { todayIn } from "./log/dates";
import { logDay, ME, TARTA, TOMATE } from "./test-utils";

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
const SIGN_UP = {
  ...CREDENTIALS,
  "Confirm password": CREDENTIALS.Password,
  "Household name": "Casa",
};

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

test("logging in opens the dashboard", async () => {
  renderAt("/accounts/login/", { "/api/v1/auth/login": [200, ME] });

  await submit("Log in", CREDENTIALS);

  expect(await heading("Casa")).toBeInTheDocument();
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

test("a logged-in user opens the settings page", async () => {
  renderAt("/", { "/api/v1/auth/me": [200, ME] });

  fireEvent.click(await screen.findByRole("link", { name: "Settings" }));

  expect(await heading("Settings")).toBeInTheDocument();
});

test("a logged-in user searches foods and opens one", async () => {
  renderAt("/", {
    "/api/v1/auth/me": [200, ME],
    "/api/v1/foods?q=tomate": [200, [{ id: 7, name: "Tomate" }]],
    "/api/v1/foods/7": [200, { ...TOMATE, id: 7 }],
  });

  fireEvent.click(await screen.findByRole("link", { name: "Foods" }));
  await submit("Search", { "Search foods": "tomate" });
  fireEvent.click(await screen.findByRole("link", { name: "Tomate" }));

  expect(await heading("Tomate")).toBeInTheDocument();
});

test("a logged-in user opens today's log from the header", async () => {
  const today = todayIn(ME.household.time_zone);
  renderAt("/", {
    "/api/v1/auth/me": [200, ME],
    [`/api/v1/log/${today}`]: [200, logDay(today)],
  });

  fireEvent.click(await screen.findByRole("link", { name: "Log" }));

  expect(
    await screen.findByRole("heading", { name: "Lunch" }),
  ).toBeInTheDocument();
});

test("a logged-in user opens the recipes from the header, then one", async () => {
  renderAt("/", {
    "/api/v1/auth/me": [200, ME],
    "/api/v1/recipes?q=": [
      200,
      [{ id: 4, name: "Tarta de papa", incomplete: false }],
    ],
    "/api/v1/recipes/4": [200, TARTA],
  });

  fireEvent.click(await screen.findByRole("link", { name: "Recipes" }));
  fireEvent.click(await screen.findByRole("link", { name: "Tarta de papa" }));

  expect(await heading("Tarta de papa")).toBeInTheDocument();
});

test("a visitor is sent from the recipes page to the login page", async () => {
  renderAt("/recipes/");

  expect(await heading("Log in")).toBeInTheDocument();
});

test("a visitor is sent from the log to the login page", async () => {
  renderAt("/log/2026-12-21/");

  expect(await heading("Log in")).toBeInTheDocument();
});

test("a visitor is sent from the foods page to the login page", async () => {
  renderAt("/foods/");

  expect(await heading("Log in")).toBeInTheDocument();
});

test("a visitor is sent from the settings page to the login page", async () => {
  renderAt("/settings/");

  expect(await heading("Log in")).toBeInTheDocument();
});

const CABIN = { id: 2, name: "Cabin", role: "member", time_zone: "UTC" };

test("a member of several households picks one, and can switch", async () => {
  const households = [...ME.households, CABIN];
  renderAt("/", {
    "/api/v1/auth/me": [200, { ...ME, household: null, households }],
    "/api/v1/households/2/select": [
      200,
      { ...ME, household: CABIN, households },
    ],
  });

  fireEvent.click(await screen.findByRole("button", { name: "Cabin" }));
  expect(await heading("Cabin")).toBeInTheDocument();

  fireEvent.click(screen.getByRole("link", { name: "Switch household" }));
  expect(await heading("Choose a household")).toBeInTheDocument();
});

test("a single household offers no switch", async () => {
  renderAt("/", { "/api/v1/auth/me": [200, ME] });

  expect(await heading("Casa")).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: "Switch household" })).toBeNull();
});

test("an invite link opens the invite page", async () => {
  renderAt("/accounts/invite/abc/", {
    "/api/v1/invites/abc": [200, { household_name: "Casa" }],
  });

  expect(await heading("Join Casa")).toBeInTheDocument();
});
