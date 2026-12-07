"use client";

import { Sidebar } from "@/components/Sidebar";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { useLang } from "@/hooks/useLang";

export function AppShell({ children }: { children: React.ReactNode }) {
  const { online } = useBackendStatus();
  const { t } = useLang();

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex-1 overflow-y-auto">
        {online === false && (
          <div className="border-b border-destructive/40 bg-destructive/10 px-8 py-3">
            <p className="text-sm font-bold text-destructive">{t("sidebar_backend_offline_banner")}</p>
            <p className="mt-0.5 text-xs text-muted-foreground">{t("sidebar_backend_offline_hint")}</p>
          </div>
        )}
        <div className="mx-auto max-w-4xl px-8 py-8">{children}</div>
      </div>
    </div>
  );
}
