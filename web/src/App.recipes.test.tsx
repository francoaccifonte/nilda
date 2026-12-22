import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import App from "./App";
import AuthProvider from "./auth/AuthProvider";
import { ME, stubApi, TARTA, type Reply } from "./test-utils";

afterEach(() => vi.unstubAllGlobals());

function renderAt(
  path: string,
  me: Reply,
  replies: Record<string, Reply[]> = {},
) {
  stubApi({ "/auth/me": [me], ...replies });
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

const heading = (name: string) => screen.findByRole("heading", { name });

test("a logged-in user opens the recipes from the header, then one", async () => {
  renderAt("/", [200, ME], {
    "/recipes?q=": [
      [200, [{ id: 4, name: "Tarta de papa", incomplete: false }]],
    ],
    "/recipes/4": [[200, TARTA]],
  });

  fireEvent.click(await screen.findByRole("link", { name: "Recipes" }));
  fireEvent.click(await screen.findByRole("link", { name: "Tarta de papa" }));

  expect(await heading("Tarta de papa")).toBeInTheDocument();
});

test.each(["/recipes/", "/recipes/new/", "/recipes/4/", "/recipes/4/edit/"])(
  "a visitor is sent from %s to the login page",
  async (path) => {
    renderAt(path, [401, { detail: "Unauthorized" }]);

    expect(await heading("Log in")).toBeInTheDocument();
  },
);
