import { apiFetch, apiFetchBlob } from "@/lib/api";
import type { ConsultPayload, ConsultResult, ConsultationHistoryItem } from "@/lib/types";

export const consultService = {
  run: (payload: ConsultPayload, authenticated: boolean) =>
    apiFetch<ConsultResult>(authenticated ? "/consult/authenticated" : "/consult", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  history: () => apiFetch<ConsultationHistoryItem[]>("/consult/history"),

  pdf: (payload: ConsultPayload) =>
    apiFetchBlob("/report/pdf", { method: "POST", body: JSON.stringify(payload) }),

  voice: (payload: ConsultPayload, lang: string) =>
    apiFetchBlob(`/report/voice?lang=${lang}`, { method: "POST", body: JSON.stringify(payload) }),
};
