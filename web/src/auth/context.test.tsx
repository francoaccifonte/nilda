import { renderHook } from "@testing-library/react";

import { useAuth } from "./context";

test("useAuth fails outside the provider", () => {
  vi.spyOn(console, "error").mockImplementation(() => {});

  expect(() => renderHook(useAuth)).toThrow("useAuth requires AuthProvider");

  vi.restoreAllMocks();
});
