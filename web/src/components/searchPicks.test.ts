import { stubApi } from "../test-utils";
import { searchPicks } from "./searchPicks";

afterEach(() => vi.unstubAllGlobals());

const TARTA = { id: 1, name: "Tarta de papa", incomplete: false };
const PAPA = { id: 1, name: "Papa" };

test("lists the recipes, marked, then the foods", async () => {
  stubApi({
    "/recipes?q=papa": [[200, [TARTA]]],
    "/foods?q=papa": [[200, [PAPA]]],
  });

  expect(await searchPicks("papa", true)).toEqual({
    picks: [{ id: 1, name: "Tarta de papa", recipe: true }, PAPA],
    error: null,
    unauthorized: false,
  });
});

test("without recipes searches foods only", async () => {
  const fetch = stubApi({ "/foods?q=papa": [[200, [PAPA]]] });

  expect((await searchPicks("papa", false)).picks).toEqual([PAPA]);
  expect(fetch).toHaveBeenCalledTimes(1);
});

test("a failed search keeps what loaded and says why", async () => {
  stubApi({
    "/recipes?q=papa": [[500, { detail: "Server error" }]],
    "/foods?q=papa": [[200, [PAPA]]],
  });

  expect(await searchPicks("papa", true)).toEqual({
    picks: [PAPA],
    error: "Server error",
    unauthorized: false,
  });
});

test("a lost session is unauthorized", async () => {
  stubApi({ "/foods?q=papa": [[401, { detail: "Unauthorized" }]] });

  expect((await searchPicks("papa", false)).unauthorized).toBe(true);
});

test("a network failure gives the generic error", async () => {
  stubApi({ "/foods?q=papa": ["offline"] });

  expect(await searchPicks("papa", false)).toEqual({
    picks: [],
    error: "Something went wrong. Try again.",
    unauthorized: false,
  });
});
