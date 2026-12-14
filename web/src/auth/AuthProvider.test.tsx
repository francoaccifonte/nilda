import { fireEvent, render, screen } from "@testing-library/react";

import { ME, stubApi, type Reply } from "../test-utils";
import AuthProvider from "./AuthProvider";
import { useAuth } from "./context";

afterEach(() => vi.unstubAllGlobals());

function Probe() {
  const { me, status, retry } = useAuth();
  return (
    <button onClick={retry}>
      {status} {me?.email ?? "anonymous"}
    </button>
  );
}

function renderProvider(replies: Record<string, Reply[]>) {
  stubApi(replies);
  render(
    <AuthProvider>
      <Probe />
    </AuthProvider>,
  );
}

test("loads the logged-in user", async () => {
  renderProvider({ "/auth/me": [[200, ME]] });

  expect(screen.getByRole("button")).toHaveTextContent("loading");
  expect(await screen.findByText(`ready ${ME.email}`)).toBeInTheDocument();
});

test("treats a 401 as anonymous", async () => {
  renderProvider({ "/auth/me": [[401]] });

  expect(await screen.findByText("ready anonymous")).toBeInTheDocument();
});

test.each<[string, Record<string, Reply[]>]>([
  ["a 500", { "/auth/me": [[500]] }],
  ["a 403", { "/auth/me": [[403]] }],
  ["a network failure", { "/auth/csrf": ["offline"] }],
])("%s is an error, not a logout", async (_, replies) => {
  renderProvider(replies);

  expect(await screen.findByText("error anonymous")).toBeInTheDocument();
});

test("retry loads the session again", async () => {
  renderProvider({ "/auth/me": [[500], [200, ME]] });

  fireEvent.click(await screen.findByText("error anonymous"));

  expect(await screen.findByText(`ready ${ME.email}`)).toBeInTheDocument();
});
