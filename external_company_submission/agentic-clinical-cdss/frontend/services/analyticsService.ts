import { apiFetch } from "@/lib/api";
import type { AnalyticsSummary } from "@/lib/types";

export const analyticsService = {
  summary: () => apiFetch<AnalyticsSummary>("/analytics/summary"),
};
