"use client";

import { useEffect, useState, useCallback } from "react";
import { AppShell } from "@/components/AppShell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useLang } from "@/hooks/useLang";
import { analyticsService } from "@/services/analyticsService";
import type { AnalyticsSummary } from "@/lib/types";

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <Card>
      <CardContent className="pt-5">
        <p className="text-2xl font-extrabold text-primary">{value}</p>
        <p className="mt-1 text-xs text-muted-foreground">{label}</p>
      </CardContent>
    </Card>
  );
}

function BarList({ items, emptyLabel }: { items: { label: string; count: number }[]; emptyLabel: string }) {
  const max = Math.max(1, ...items.map((i) => i.count));
  if (items.length === 0) return <p className="text-sm text-muted-foreground">{emptyLabel}</p>;
  return (
    <div className="space-y-2">
      {items.map((item) => (
        <div key={item.label} className="flex items-center gap-3 text-sm">
          <div className="w-36 flex-shrink-0 truncate">{item.label}</div>
          <div className="h-2.5 flex-1 overflow-hidden rounded bg-muted">
            <div className="h-full bg-primary" style={{ width: `${(item.count / max) * 100}%` }} />
          </div>
          <div className="w-6 text-right text-muted-foreground">{item.count}</div>
        </div>
      ))}
    </div>
  );
}

export default function DashboardPage() {
  const { t } = useLang();
  const [data, setData] = useState<AnalyticsSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setError(null);
    analyticsService
      .summary()
      .then(setData)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- initial data fetch on mount
    load();
  }, [load]);

  return (
    <AppShell>
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">{t("dash_title")}</h1>
            <p className="mt-1 text-sm text-muted-foreground">{t("dash_subtitle")}</p>
          </div>
          <Button variant="outline" size="sm" onClick={load}>
            {t("dash_refresh")}
          </Button>
        </div>

        {error && <p className="text-sm text-destructive">Could not reach backend. ({error})</p>}

        {data && (
          <>
            <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-4">
              <StatCard label={t("dash_total")} value={data.total_consultations} />
              <StatCard label={t("dash_avg_age")} value={data.average_patient_age ?? "—"} />
              <StatCard label={t("dash_chatbot_queries")} value={data.total_chatbot_queries} />
              <StatCard label={t("dash_safety_blocks")} value={data.safety_action_breakdown.BLOCKED || 0} />
            </div>

            <Card className="mb-4">
              <CardHeader>
                <CardTitle>{t("dash_top_conditions")}</CardTitle>
              </CardHeader>
              <CardContent>
                <BarList
                  items={data.top_predicted_diseases.map((d) => ({ label: d.disease, count: d.count }))}
                  emptyLabel={t("dash_no_data")}
                />
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>{t("dash_safety_breakdown")}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-1.5 text-sm">
                {Object.entries(data.safety_action_breakdown).length ? (
                  Object.entries(data.safety_action_breakdown).map(([k, v]) => (
                    <div key={k} className="flex justify-between border-b py-1.5 last:border-0">
                      <span className="text-muted-foreground">{k}</span>
                      <span>{v}</span>
                    </div>
                  ))
                ) : (
                  <p className="text-muted-foreground">{t("dash_no_data")}</p>
                )}
              </CardContent>
            </Card>
          </>
        )}
    </AppShell>
  );
}
