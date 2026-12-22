import { render, screen } from "@testing-library/react";

import { stubApi, TOMATE, type Reply } from "../test-utils";
import { usePortions } from "./usePortions";

afterEach(() => vi.unstubAllGlobals());

function Probe({ foodId }: { foodId: number | null }) {
  const portions = usePortions(foodId);
  if (!portions) return <p>loading</p>;
  return <p>{portions.map((p) => p.description).join(", ") || "none"}</p>;
}

test("loads the food's portions", async () => {
  const fetch = stubApi({ "/foods/1": [[200, TOMATE]] });

  render(<Probe foodId={1} />);

  expect(await screen.findByText("1 cherry")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith("/api/v1/foods/1", expect.anything());
});

test("without a food there are none", () => {
  const fetch = stubApi();

  render(<Probe foodId={null} />);

  expect(screen.getByText("none")).toBeInTheDocument();
  expect(fetch).not.toHaveBeenCalled();
});

test("another food's portions are not shown while it loads", async () => {
  stubApi({ "/foods/1": [[200, TOMATE]], "/foods/2": [[404]] });
  const { rerender } = render(<Probe foodId={1} />);
  await screen.findByText("1 cherry");

  rerender(<Probe foodId={2} />);

  expect(screen.getByText("loading")).toBeInTheDocument();
});

test.each<[string, Reply]>([
  ["a missing food", [404, { detail: "Not Found" }]],
  ["a network failure", "offline"],
])("%s has none", async (_, reply) => {
  const fetch = stubApi({ "/foods/1": [reply] });

  render(<Probe foodId={1} />);

  expect(await screen.findByText("none")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalled();
});
