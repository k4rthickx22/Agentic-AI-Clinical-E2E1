"use client";

import * as React from "react";
import { dict, type Lang } from "@/lib/i18n";

interface LangContextValue {
  lang: Lang;
  setLang: (l: Lang) => void;
  t: (key: keyof typeof dict) => string;
}

const LangContext = React.createContext<LangContextValue | null>(null);

export function LangProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = React.useState<Lang>("en");
  const [hydrated, setHydrated] = React.useState(false);

  React.useEffect(() => {
    const stored = window.localStorage.getItem("lang") as Lang | null;
    if (stored === "en" || stored === "ta" || stored === "hi") {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- one-time hydration from localStorage on mount
      setLangState(stored);
    }
    setHydrated(true);
  }, []);

  const setLang = React.useCallback((l: Lang) => {
    window.localStorage.setItem("lang", l);
    setLangState(l);
  }, []);

  const t = React.useCallback((key: keyof typeof dict) => dict[key]?.[lang] ?? dict[key]?.en ?? key, [lang]);

  if (!hydrated) return null;

  return <LangContext.Provider value={{ lang, setLang, t }}>{children}</LangContext.Provider>;
}

export function useLang() {
  const ctx = React.useContext(LangContext);
  if (!ctx) throw new Error("useLang must be used inside LangProvider");
  return ctx;
}
