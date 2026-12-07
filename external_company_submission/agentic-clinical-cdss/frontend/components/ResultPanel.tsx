"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useLang } from "@/hooks/useLang";
import type { ConsultResult, ConsultPayload } from "@/lib/types";
import { consultService } from "@/services/consultService";
import { EmergencyCard } from "@/components/EmergencyCard";

function severityVariant(band: string) {
  if (band === "LOW") return "success" as const;
  if (band === "MODERATE") return "warning" as const;
  return "destructive" as const;
}

function safetyVariant(action: string) {
  if (action === "APPROVED") return "success" as const;
  if (action === "MODIFIED") return "warning" as const;
  return "destructive" as const;
}

export function ResultPanel({ result, payload }: { result: ConsultResult; payload: ConsultPayload }) {
  const { t } = useLang();
  const [voiceUrl, setVoiceUrl] = useState<string | null>(null);
  const [busy, setBusy] = useState<"pdf" | "voice" | null>(null);

  if (result.status === "EMERGENCY_ESCALATION") {
    return (
      <div className="space-y-4">
        <Card className="border-destructive bg-destructive/5">
          <CardContent className="pt-5">
            <p className="font-bold text-destructive">{t("result_emergency_title")}</p>
            <p className="mt-1 text-sm">{result.message}</p>
            <p className="mt-1 text-xs text-muted-foreground">{result.reason}</p>
          </CardContent>
        </Card>
        {result.emergency_contacts && <EmergencyCard contacts={result.emergency_contacts} prominent />}
      </div>
    );
  }

  const { diagnosis, treatment, severity, final_safety_check, followup_questions, triage, safety_filter, drug_interactions, proactive_history_note } = result;
  const drug = treatment.drug || {};

  async function downloadPdf() {
    setBusy("pdf");
    try {
      const blob = await consultService.pdf(payload);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "consultation_report.pdf";
      a.click();
    } catch {
      alert("Could not generate PDF.");
    } finally {
      setBusy(null);
    }
  }

  async function playVoice() {
    setBusy("voice");
    try {
      const blob = await consultService.voice(payload, payload.lang || "en");
      setVoiceUrl(URL.createObjectURL(blob));
    } catch (e) {
      alert(e instanceof Error ? e.message : "Voice generation failed.");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="space-y-4">
      {severity.band === "HIGH" && (
        <Card className="border-destructive bg-destructive/10">
          <CardContent className="flex items-center gap-3 pt-5">
            <span className="text-2xl">⚠️</span>
            <div>
              <p className="font-bold text-destructive">{t("result_critical_title")}</p>
              <p className="text-sm text-destructive">{t("result_critical_message")}</p>
            </div>
          </CardContent>
        </Card>
      )}

      {result.localized_summary && (
        <Card className="border-primary bg-secondary">
          <CardContent className="pt-5 text-sm">
            {result.localized_summary.text}
            {!result.localized_summary.translated && (
              <span className="text-muted-foreground"> (translation unavailable — showing English)</span>
            )}
          </CardContent>
        </Card>
      )}

      {final_safety_check.action === "BLOCKED" && (
        <Card className="border-destructive bg-destructive/5">
          <CardContent className="pt-5 text-sm">
            <strong>{final_safety_check.triggered_rules.join("; ")}</strong>
          </CardContent>
        </Card>
      )}
      {final_safety_check.warnings.map((w, i) => (
        <Card key={i} className="border-primary bg-secondary">
          <CardContent className="pt-5 text-sm">{w}</CardContent>
        </Card>
      ))}

      {drug_interactions?.interactions.map((interaction, i) => (
        <Card
          key={i}
          className={interaction.severity === "MAJOR" ? "border-destructive bg-destructive/10" : "border-warning bg-warning/10"}
        >
          <CardContent className="pt-5 text-sm">
            <p className={`font-bold ${interaction.severity === "MAJOR" ? "text-destructive" : "text-warning"}`}>
              ⚠️ {t("result_interaction_title")}: {interaction.with}
            </p>
            <p className="mt-1">{interaction.description}</p>
          </CardContent>
        </Card>
      ))}

      {proactive_history_note && (
        <Card className="border-primary bg-secondary">
          <CardContent className="pt-5 text-sm">
            📋 {proactive_history_note}
          </CardContent>
        </Card>
      )}

      {result.emergency_contacts && (
        <EmergencyCard contacts={result.emergency_contacts} prominent={severity.band === "HIGH"} />
      )}

      <div className="grid gap-4 md:grid-cols-[1.3fr_1fr]">
        <div className="space-y-4">
          <Card>
            <CardHeader className="flex-row items-center justify-between space-y-0">
              <CardTitle>{t("result_predicted")}</CardTitle>
              <Badge variant={severityVariant(severity.band)}>
                {severity.band} · {severity.score}/100
                {severity.reported_temperature_f ? ` · ${severity.reported_temperature_f.toFixed(1)}°F` : ""}
              </Badge>
            </CardHeader>
            <CardContent>
              <p className="text-xl font-bold text-primary">{diagnosis.predicted_disease}</p>
              <p className="mt-1 text-sm text-muted-foreground">
                {t("result_confidence")} {(diagnosis.confidence * 100).toFixed(1)}% · {t("result_source")}:{" "}
                {diagnosis.decision_source} · ICD-10: {diagnosis.icd10_code || "N/A"}
              </p>
              {diagnosis.llm_fallback?.used && (
                <p className="mt-2 text-xs text-muted-foreground">
                  {diagnosis.llm_fallback.reasoning || diagnosis.llm_fallback.error}
                </p>
              )}
              <p className="mt-3 mb-1 text-sm font-semibold">{t("result_other_candidates")}</p>
              <ul className="list-disc space-y-1 pl-5 text-sm">
                {diagnosis.candidates.map((c, i) => (
                  <li key={i}>
                    {c[0]} — {(Number(c[1]) * 100).toFixed(1)}%
                  </li>
                ))}
              </ul>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>{t("result_treatment")}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">{t("result_drug")}</span>
                <span>{drug.drug_name || t("result_drug_none")}</span>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">{t("result_dosage")}</span>
                <span>{treatment.dosage || "N/A"}</span>
              </div>
              <div className="flex items-center justify-between py-1.5">
                <span className="text-muted-foreground">{t("result_safety_check")}</span>
                <Badge variant={safetyVariant(final_safety_check.action)}>{final_safety_check.action}</Badge>
              </div>
              {treatment.substitution_note && (
                <p className="text-xs text-muted-foreground">{treatment.substitution_note}</p>
              )}
              {treatment.lifestyle.length > 0 && (
                <>
                  <p className="mt-2 font-semibold">{t("result_lifestyle")}</p>
                  <ul className="list-disc space-y-1 pl-5">
                    {treatment.lifestyle.map((l, i) => (
                      <li key={i}>{l}</li>
                    ))}
                  </ul>
                </>
              )}
              <p className="mt-2 text-xs text-muted-foreground">
                <strong>{t("result_seek_care")}:</strong> {treatment.when_to_seek_care || "N/A"}
              </p>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>{t("result_followup")}</CardTitle>
            </CardHeader>
            <CardContent className="text-sm">
              {followup_questions.length ? (
                <ul className="list-disc space-y-1 pl-5">
                  {followup_questions.map((q) => (
                    <li key={q.id}>{q.text}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-muted-foreground">{t("result_followup_none")}</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>{t("result_pipeline_info")}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-1.5 text-sm">
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t("result_consultation_id")}</span>
                <span>#{result.consultation_id}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t("result_execution_time")}</span>
                <span>{result.execution_time_ms} ms</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t("result_triage_category")}</span>
                <span>{triage.category || "N/A"}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t("result_overspecific")}</span>
                <span>{safety_filter.over_specific_diagnosis_flag ? t("result_yes") : t("result_no")}</span>
              </div>
            </CardContent>
          </Card>

          <div className="flex flex-wrap gap-2">
            <Button size="sm" onClick={downloadPdf} disabled={busy === "pdf"}>
              {busy === "pdf" ? t("result_generating") : t("result_download_pdf")}
            </Button>
            <Button size="sm" variant="outline" onClick={playVoice} disabled={busy === "voice"}>
              {busy === "voice" ? t("result_generating") : t("result_play_voice")}
            </Button>
          </div>
          {voiceUrl && <audio controls src={voiceUrl} className="w-full" autoPlay />}
        </div>
      </div>
    </div>
  );
}
