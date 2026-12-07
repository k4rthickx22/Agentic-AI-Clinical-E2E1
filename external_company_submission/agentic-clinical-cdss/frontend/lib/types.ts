export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ConsultPayload {
  patient_name?: string;
  symptoms: string;
  age?: number | null;
  gender?: string | null;
  allergies?: string[];
  conditions?: string[];
  current_medications?: string[];
  lang?: "en" | "ta" | "hi";
}

export interface DiagnosisCandidate extends Array<string | number> {
  0: string;
  1: number;
}

export interface Diagnosis {
  predicted_disease: string;
  confidence: number;
  decision_source: string;
  candidates: DiagnosisCandidate[];
  icd10_code: string | null;
  llm_fallback: {
    used: boolean;
    predicted_disease: string | null;
    reasoning: string | null;
    error: string | null;
  } | null;
}

export interface Treatment {
  drug: Record<string, string> | Record<string, never>;
  dosage: string | null;
  lifestyle: string[];
  when_to_seek_care: string | null;
  guideline_citation: string | null;
  substitution_note: string | null;
  eligible_alternatives: string[];
}

export interface Severity {
  score: number;
  band: "LOW" | "MODERATE" | "HIGH";
  breakdown: Record<string, number>;
  disclaimer: string;
  reported_temperature_f?: number;
}

export interface SafetyCheck {
  passed: boolean;
  action: "APPROVED" | "BLOCKED" | "MODIFIED";
  triggered_rules: string[];
  final_drug: Record<string, string> | null;
  warnings: string[];
}

export interface FollowupQuestion {
  id: string;
  text: string;
  type: string;
  options: string[] | null;
}

export interface ConsultResult {
  status: "COMPLETED" | "EMERGENCY_ESCALATION";
  message?: string;
  reason?: string;
  diagnosis: Diagnosis;
  triage: { passed: boolean; action: string; reason: string; category?: string };
  safety_filter: { over_specific_diagnosis_flag: boolean; note: string };
  followup_questions: FollowupQuestion[];
  treatment: Treatment;
  severity: Severity;
  final_safety_check: SafetyCheck;
  execution_time_ms: number;
  consultation_id: number;
  localized_summary?: { text: string; translated: boolean; error: string | null };
  emergency_contacts?: EmergencyContacts;
  drug_interactions?: { checked: boolean; interactions: DrugInteraction[] };
  proactive_history_note?: string;
}

export interface DrugInteraction {
  with: string;
  severity: "MAJOR" | "MODERATE";
  description: string;
}

export interface EmergencyContacts {
  ambulance_number: string;
  national_emergency_number: string;
  poison_control_number: string;
  nearby_hospitals_search_url: string;
  note: string;
}

export interface ConsultationHistoryItem {
  id: number;
  patient_name: string;
  age: number | null;
  gender: string | null;
  symptoms: string;
  predicted_disease: string | null;
  treatment: Treatment | null;
  triage: unknown;
  drug_safety: SafetyCheck | null;
}

export interface AnalyticsSummary {
  total_consultations: number;
  average_patient_age: number | null;
  top_predicted_diseases: { disease: string; count: number }[];
  safety_action_breakdown: Record<string, number>;
  total_chatbot_queries: number;
}
