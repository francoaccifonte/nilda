import { createContext, useContext } from "react";

import type { Me } from "../api/auth";

export const AuthContext = createContext<{
  me: Me | null;
  setMe: (me: Me | null) => void;
  loading: boolean;
} | null>(null);

export function useAuth() {
  const auth = useContext(AuthContext);
  if (!auth) throw new Error("useAuth requires AuthProvider");
  return auth;
}
