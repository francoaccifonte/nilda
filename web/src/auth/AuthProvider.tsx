import { useEffect, useState, type ReactNode } from "react";

import * as api from "../api/auth";
import { AuthContext } from "./context";

export default function AuthProvider({ children }: { children: ReactNode }) {
  const [me, setMe] = useState<api.Me | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        await api.csrf();
        const { status, data } = await api.me();
        if (status === 200) setMe(data as api.Me);
      } finally {
        setLoading(false);
      }
    }
    void load();
  }, []);

  return <AuthContext value={{ me, setMe, loading }}>{children}</AuthContext>;
}
