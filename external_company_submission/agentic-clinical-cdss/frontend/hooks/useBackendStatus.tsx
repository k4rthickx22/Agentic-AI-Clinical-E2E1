"use client";

import { useEffect, useState, useCallback } from "react";
import { getApiBase } from "@/lib/api";

export function useBackendStatus() {
  const [online, setOnline] = useState<boolean | null>(null);

  const check = useCallback(async () => {
    try {
      const res = await fetch(`${getApiBase()}/health`, { cache: "no-store" });
      setOnline(res.ok);
    } catch {
      setOnline(false);
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- initial + polling health check
    check();
    const id = setInterval(check, 10000);
    return () => clearInterval(id);
  }, [check]);

  return { online, recheck: check };
}
