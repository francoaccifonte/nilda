import { render, screen } from "@testing-library/react";
import type { ReactNode } from "react";

import { AuthContext } from "../auth/context";
import { stubApi, TOMATE, type Reply } from "../test-utils";
import { usePortions } from "./usePortions";

afterEach(() => vi.unstubAllGlobals());

const setMe = vi.fn();

function wrapper({ children }: { children: ReactNode }) {
  return (
    <AuthContext value={{ me: null, setMe, status: "ready", retry: vi.fn() }}>
      {children}
    </AuthContext>
  );
}

function Probe({ foodId }: { foodId: number | null }) {
  const { portions, error } = usePortions(foodId);
  if (!portions) return <p>loading</p>;
  return (
    <>
      <p>{portions.map((p) => p.description).join(", ") || "none"}</p>
      {error && <p role="alert">{error}</p>}
    </>
  );
}

test("loads the food's portions", async () => {
  const fetch = stubApi({ "/foods/1": [[200, TOMATE]] });

  render(<Probe foodId={1} />, { wrapper });

  expect(await screen.findByText("1 cherry")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith("/api/v1/foods/1", expect.anything());
});

test("without a food there are none", () => {
  const fetch = stubApi();

  render(<Probe foodId={null} />, { wrapper });

  expect(screen.getByText("none")).toBeInTheDocument();
  expect(fetch).not.toHaveBeenCalled();
});

test("another food's portions are not shown while it loads", async () => {
  stubApi({ "/foods/1": [[200, TOMATE]], "/foods/2": [[404]] });
  const { rerender } = render(<Probe foodId={1} />, { wrapper });
  await screen.findByText("1 cherry");

  rerender(<Probe foodId={2} />);

  expect(screen.getByText("loading")).toBeInTheDocument();
});

test.each<[string, Reply, string]>([
  ["a missing food", [404, { detail: "Not Found" }], "Not Found"],
  ["a network failure", "offline", "Something went wrong. Try again."],
])("%s has none, and says why", async (_, reply, why) => {
  const fetch = stubApi({ "/foods/1": [reply] });

  render(<Probe foodId={1} />, { wrapper });

  expect(await screen.findByText("none")).toBeInTheDocument();
  expect(screen.getByRole("alert")).toHaveTextContent(why);
  expect(fetch).toHaveBeenCalled();
});

test("a lost session logs out", async () => {
  stubApi({ "/foods/1": [[401, { detail: "Unauthorized" }]] });

  render(<Probe foodId={1} />, { wrapper });

  await vi.waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
