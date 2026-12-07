"use client";

import * as React from "react";
import type { User } from "@/lib/types";

interface AuthContextValue {
  user: User | null;
  token: string | null;
  login: (token: string, user: User) => void;
  logout: () => void;
}

const AuthContext = React.createContext<AuthContextValue | null>(null);

function readStoredAuth(): { token: string | null; user: User | null } {
  try {
    const t = window.localStorage.getItem("token");
    const u = window.localStorage.getItem("user");
    if (t && u) {
      return { token: t, user: JSON.parse(u) as User };
    }
  } catch {
    // Malformed localStorage data (e.g. from an older session) -- treat
    // as logged out rather than crashing the whole provider.
  }
  return { token: null, user: null };
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<User | null>(null);
  const [token, setToken] = React.useState<string | null>(null);
  const [hydrated, setHydrated] = React.useState(false);

  React.useEffect(() => {
    const stored = readStoredAuth();
    if (stored.token && stored.user) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- one-time hydration from localStorage on mount; localStorage is unavailable during SSR so this must run in an effect
      setToken(stored.token);
      setUser(stored.user);
    }
    setHydrated(true);

    // Keep auth state in sync across browser tabs: if the user logs in
    // or out in one tab, other already-open tabs (e.g. one still sitting
    // on /landing from before login) pick up the change instead of
    // showing stale "signed out" UI until a manual reload.
    function onStorage(e: StorageEvent) {
      if (e.key === "token" || e.key === "user" || e.key === null) {
        const current = readStoredAuth();
        setToken(current.token);
        setUser(current.user);
      }
    }
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);

  const login = React.useCallback((t: string, u: User) => {
    window.localStorage.setItem("token", t);
    window.localStorage.setItem("user", JSON.stringify(u));
    setToken(t);
    setUser(u);
  }, []);

  const logout = React.useCallback(() => {
    window.localStorage.removeItem("token");
    window.localStorage.removeItem("user");
    setToken(null);
    setUser(null);
  }, []);

  if (!hydrated) return null;

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = React.useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
