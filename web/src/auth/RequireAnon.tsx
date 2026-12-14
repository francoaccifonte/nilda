import type { ReactNode } from "react";
import { Navigate } from "react-router";

import { useAuth } from "./context";

export default function RequireAnon({ children }: { children: ReactNode }) {
  return useAuth().me ? <Navigate to="/" replace /> : children;
}
