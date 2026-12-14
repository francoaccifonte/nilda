import { useEffect, useState, type ReactNode } from "react";

import * as api from "../api/auth";
import { AuthContext } from "./context";

export default function AuthProvider({ children }: { children: ReactNode }) {
  const [me, setMe] = useState<api.Me | null>(null);
  const [status, setStatus] = useState<"loading" | "error" | "ready">(
    "loading",
  );
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    async function load() {
      try {
        await api.csrf();
        const response = await api.me();
        if (response.status === 200) setMe(response.data as api.Me);
        // Only 401 means anonymous.
        else if (response.status !== 401) return setStatus("error");
        setStatus("ready");
      } catch {
        setStatus("error");
      }
    }
    void load();
  }, [attempt]);

  function retry() {
    setStatus("loading");
    setAttempt((n) => n + 1);
  }

  return (
    <AuthContext value={{ me, setMe, status, retry }}>{children}</AuthContext>
  );
}
