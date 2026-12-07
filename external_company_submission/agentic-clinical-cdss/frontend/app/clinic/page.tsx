"use client";

import { useState } from "react";
import { AppShell } from "@/components/AppShell";
import { ConsultForm } from "@/components/ConsultForm";
import { ResultPanel } from "@/components/ResultPanel";
import { useAuth } from "@/hooks/useAuth";
import { useLang } from "@/hooks/useLang";
import { useToast } from "@/hooks/useToast";
import { consultService } from "@/services/consultService";
import type { ConsultPayload, ConsultResult } from "@/lib/types";

export default function HomePage() {
  const { user } = useAuth();
  const { t } = useLang();
  const { show } = useToast();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ConsultResult | null>(null);
  const [lastPayload, setLastPayload] = useState<ConsultPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(payload: ConsultPayload) {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await consultService.run(payload, !!user);
      setResult(res);
      setLastPayload(payload);

      // Real-time notifications for key pipeline events
      if (res.status === "EMERGENCY_ESCALATION") {
        show("Emergency escalation triggered — see the alert below.", "destructive");
      } else {
        if (res.severity.band === "HIGH") {
          show("Severity assessed as HIGH — review the critical warning.", "destructive");
        }
        if (res.final_safety_check.action === "BLOCKED") {
          show("A medication was blocked by the safety layer.", "warning");
        }
        if (res.drug_interactions?.interactions.length) {
          show("Drug-drug interaction detected with a reported current medication.", "warning");
        }
        if (res.proactive_history_note) {
          show("Recurring consultation pattern detected — see note in results.", "info");
        }
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-2xl font-bold tracking-tight">{t("checker_title")}</h1>
        <p className="mt-1 text-sm text-muted-foreground">{t("checker_subtitle")}</p>
      </div>

      <div className="space-y-6">
        <ConsultForm onSubmit={handleSubmit} loading={loading} />

        {error && (
          <p className="rounded-md border border-destructive bg-destructive/5 px-4 py-3 text-sm text-destructive">
            Could not reach the backend. Start it with{" "}
            <code className="rounded bg-secondary px-1.5 py-0.5">uvicorn app.main:app --port 8000</code> and
            reload. ({error})
          </p>
        )}

        {result && lastPayload && <ResultPanel result={result} payload={lastPayload} />}
      </div>
    </AppShell>
  );
}
