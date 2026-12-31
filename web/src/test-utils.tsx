import { render } from "@testing-library/react";
import type { ReactNode } from "react";
import { MemoryRouter, Route, Routes, useLocation } from "react-router";

import type { Me } from "./api/auth";
import { AuthContext } from "./auth/context";

const CASA = {
  id: 1,
  name: "Casa",
  role: "owner",
  time_zone: "America/Argentina/Buenos_Aires",
};

export const ME = {
  email: "ana@example.com",
  language: "en" as const,
  household: CASA,
  households: [CASA],
};

/** A curated food, as the API returns it. */
export const TOMATE = {
  id: 1,
  name: "Tomate",
  source: "usda",
  kcal: 18,
  protein_g: 0.88,
  carbs_g: 3.89,
  fat_g: 0.2,
  fiber_g: 1.2,
  sugar_g: null,
  sat_fat_g: 0.028,
  sodium_mg: 5,
  portions: [{ id: 9, description: "1 cherry", grams: 17 }],
};

/** A status and JSON body, or "offline" for a network failure. */
export type Reply = [number, object?] | "offline";

/**
 * Stubs `fetch`: each API path answers with its replies in order, repeating the
 * last one. Unlisted paths answer 204.
 */
export function stubApi(replies: Record<string, Reply[]> = {}) {
  const fetch = vi.fn(async (url: string, init?: RequestInit) => {
    void init;
    const queue = replies[url.replace("/api/v1", "")] ?? [[204]];
    const reply = queue.length > 1 ? queue.shift()! : queue[0];
    if (reply === "offline") throw new TypeError("Failed to fetch");
    const [status, body] = reply;
    return body
      ? Response.json(body, { status })
      : new Response(null, { status });
  });
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

function CurrentPath() {
  return `at ${useLocation().pathname}`;
}

/**
 * Renders with a fake session, at "/start" or `path` matching `route`; other
 * routes show their path.
 */
export function renderWithAuth(
  ui: ReactNode,
  { me = null as Me | null, path = "/start", route = "/start" } = {},
) {
  const setMe = vi.fn();
  render(
    <AuthContext value={{ me, setMe, status: "ready", retry: vi.fn() }}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path={route} element={ui} />
          <Route path="/" element="at /" />
          <Route path="/accounts/login/" element="at /accounts/login/" />
          <Route path="*" element={<CurrentPath />} />
        </Routes>
      </MemoryRouter>
    </AuthContext>,
  );
  return { setMe };
}

const NO_TOTALS = {
  kcal: 0,
  protein_g: 0,
  carbs_g: 0,
  fat_g: 0,
  incomplete: false,
};

/** A lunch line of 200 g of rice, as the API returns it. */
export const ARROZ_LINE = {
  id: 5,
  meal_type: "lunch" as const,
  ate_at: "13:00:00",
  food_id: 3,
  food_name: "Arroz blanco, cocido",
  recipe_id: null,
  recipe_name: null,
  amount: 200,
  unit: "g" as const,
  portion: null,
  grams: 200,
  totals: {
    kcal: 260,
    protein_g: 5.4,
    carbs_g: 56.3,
    fat_g: 0.6,
    incomplete: false,
  },
};

/** The log of `date`, as the API returns it: rice at lunch, else empty. */
export function logDay(date = "2026-12-21") {
  const meals = (["breakfast", "lunch", "dinner", "snack"] as const).map(
    (meal_type) =>
      meal_type === "lunch"
        ? { meal_type, lines: [ARROZ_LINE], totals: ARROZ_LINE.totals }
        : { meal_type, lines: [], totals: NO_TOTALS },
  );
  return { date, meals, totals: ARROZ_LINE.totals };
}

/** A 2-serving recipe of 2 cherry tomatoes and 0.2 kg of rice, as the API returns it. */
export const TARTA = {
  id: 4,
  name: "Tarta de papa",
  incomplete: false,
  servings: 2,
  notes: "Horno fuerte\n40 minutos",
  deleted: false,
  ingredients: [
    {
      food_id: 1,
      food_name: "Tomate",
      amount: 2,
      unit: "portion" as const,
      portion: { id: 9, description: "1 cherry" },
      grams: 34,
    },
    {
      food_id: 3,
      food_name: "Arroz blanco, cocido",
      amount: 0.2,
      unit: "kg" as const,
      portion: null,
      grams: 200,
    },
  ],
  total: { kcal: 266.1, protein_g: 5.7, carbs_g: 57.7, fat_g: 0.6 },
  per_serving: { kcal: 133.1, protein_g: 2.9, carbs_g: 28.9, fat_g: 0.3 },
};

/** 300 g of pizza per person for Ana's birthday dinner, as the API returns it. */
export const PIZZA_DINNER = {
  date: "2027-01-01",
  meal_type: "dinner" as const,
  people: 4,
  recipe: null,
  food: { id: 1, name: "Pizza" },
  amount: 300,
  unit: "g" as const,
  portion: null,
  grams: 300,
  note: "Ana's birthday",
  leftover_of: null,
  cooked_servings: null,
};

/** The current window: Sunday to Saturday, lunch and dinner, all 14 slots empty. */
export const WINDOW = {
  from: "2026-12-27",
  to: "2027-01-02",
  meal_types: ["lunch" as const, "dinner" as const],
  empty: 14,
};
