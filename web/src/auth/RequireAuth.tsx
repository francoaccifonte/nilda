import type { ReactNode } from "react";
import { Navigate } from "react-router";

import { useAuth } from "./context";

export default function RequireAuth({ children }: { children: ReactNode }) {
  return useAuth().me ? children : <Navigate to="/accounts/login/" replace />;
}
