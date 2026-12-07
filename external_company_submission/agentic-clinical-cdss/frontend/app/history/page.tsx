"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/hooks/useAuth";
import { useLang } from "@/hooks/useLang";
import { consultService } from "@/services/consultService";
import type { ConsultationHistoryItem } from "@/lib/types";

export default function HistoryPage() {
  const { user } = useAuth();
  const { t } = useLang();
  const [rows, setRows] = useState<ConsultationHistoryItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;
    consultService
      .history()
      .then(setRows)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, [user]);

  return (
    <AppShell>
      <h1 className="text-2xl font-bold tracking-tight">{t("history_title")}</h1>
        <p className="mt-1 mb-6 text-sm text-muted-foreground">{t("history_subtitle")}</p>

        <Card>
          <CardContent className="pt-5">
            {!user && <p className="text-sm text-muted-foreground">{t("history_signin_prompt")}</p>}
            {user && error && <p className="text-sm text-destructive">{error}</p>}
            {user && !error && !rows && <p className="text-sm text-muted-foreground">{t("history_loading")}</p>}
            {user && rows && rows.length === 0 && (
              <p className="text-sm text-muted-foreground">{t("history_empty")}</p>
            )}
            {user && rows && rows.length > 0 && (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left text-xs uppercase text-muted-foreground">
                      <th className="py-2 pr-3">{t("history_col_id")}</th>
                      <th className="py-2 pr-3">{t("history_col_patient")}</th>
                      <th className="py-2 pr-3">{t("history_col_symptoms")}</th>
                      <th className="py-2 pr-3">{t("history_col_predicted")}</th>
                      <th className="py-2 pr-3">{t("history_col_safety")}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((r) => (
                      <tr key={r.id} className="border-b last:border-0">
                        <td className="py-2 pr-3">#{r.id}</td>
                        <td className="py-2 pr-3">{r.patient_name}</td>
                        <td className="py-2 pr-3">{r.symptoms}</td>
                        <td className="py-2 pr-3">{r.predicted_disease || "—"}</td>
                        <td className="py-2 pr-3">
                          {r.drug_safety ? (
                            <Badge
                              variant={
                                r.drug_safety.action === "APPROVED"
                                  ? "success"
                                  : r.drug_safety.action === "MODIFIED"
                                  ? "warning"
                                  : "destructive"
                              }
                            >
                              {r.drug_safety.action}
                            </Badge>
                          ) : (
                            "—"
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
    </AppShell>
  );
}
