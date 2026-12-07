import axios from "axios";

export const getApiBaseUrl = (): string => {
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL.replace(/\/$/, "");
  }
  if (typeof window !== "undefined") {
    const host = window.location.hostname;
    if (host === "localhost" || host === "127.0.0.1" || host.startsWith("192.168.") || host.startsWith("10.")) {
      return "http://localhost:8000";
    }
  }
  return "https://mydoctor-iti2.onrender.com";
};

export const getApiUrl = (): string => `${getApiBaseUrl()}/api`;

// ── Auth helpers ──────────────────────────────────────────────
const getToken = () =>
  typeof window !== "undefined" ? localStorage.getItem("auth_token") : null;

const authHeaders = () => {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
};

// ── Auth APIs ──────────────────────────────────────────────────
/* eslint-disable-next-line @typescript-eslint/no-unused-vars */
export const registerUser = async (name: string, email: string, password: string, _role: string = "patient") => {
  const res = await axios.post(`${getApiUrl()}/auth/register`, { name, email, password });
  if (res.data.access_token) localStorage.setItem("auth_token", res.data.access_token);
  if (res.data.user) localStorage.setItem("auth_user", JSON.stringify(res.data.user));
  return res.data;
};

export const loginUser = async (email: string, password: string) => {
  const res = await axios.post(`${getApiUrl()}/auth/login`, { email, password });
  if (res.data.access_token) localStorage.setItem("auth_token", res.data.access_token);
  if (res.data.user) localStorage.setItem("auth_user", JSON.stringify(res.data.user));
  return res.data;
};

export const forgotPassword = async (email: string, newPassword: string) => {
  const res = await axios.post(`${getApiUrl()}/auth/forgot-password`, { email, new_password: newPassword });
  if (res.data.access_token) localStorage.setItem("auth_token", res.data.access_token);
  if (res.data.user) localStorage.setItem("auth_user", JSON.stringify(res.data.user));
  return res.data;
};

export const getMe = async () => {
  const res = await axios.get(`${getApiUrl()}/auth/me`, { headers: authHeaders() });
  return res.data;
};

export const updateProfile = async (name: string) => {
  const res = await axios.put(`${getApiUrl()}/auth/profile/update`, { name }, { headers: authHeaders() });
  return res.data;
};

export const getUserActivity = async () => {
  const res = await axios.get(`${getApiUrl()}/auth/activity`, { headers: authHeaders() });
  return res.data;
};

export const logout = () => {
  localStorage.removeItem("auth_token");
  localStorage.removeItem("auth_user");
};

export const getStoredUser = () => {
  if (typeof window === "undefined") return null;
  const u = localStorage.getItem("auth_user");
  return u ? JSON.parse(u) : null;
};

// ── Clinical APIs ──────────────────────────────────────────────
export const diagnosePatient = async (
  age: number | null = null,
  symptoms: string,
  gender: string = "male",
  conditions: string = "none",
  name: string = "Anonymous",
  allergies: string = "none",
  weight: number | null = null,
  signal?: AbortSignal
) => {
  const response = await axios.post(
    `${getApiUrl()}/diagnose`,
    { name, age, gender, symptoms, allergies, conditions, weight },
    { headers: authHeaders(), signal, timeout: 25000 }
  );
  return response.data;
};

export const startIntakeSession = async (
  payload: {
    name?: string;
    symptoms: string;
    age?: number | null;
    gender?: string;
    weight?: number | null;
    allergies?: string;
    conditions?: string;
  },
  signal?: AbortSignal
) => {
  const response = await axios.post(`${getApiUrl()}/intake/start`, payload, {
    headers: authHeaders(),
    signal,
    timeout: 20000,
  });
  return response.data;
};

export const sendIntakeAnswer = async (
  payload: {
    session_id: string;
    question_id: string;
    answer: string | number | boolean | string[];
    updated_patient_info?: Record<string, unknown>;
  },
  signal?: AbortSignal
) => {
  const response = await axios.post(`${getApiUrl()}/intake/answer`, payload, {
    headers: authHeaders(),
    signal,
    timeout: 20000,
  });
  return response.data;
};

export const runIntakeDiagnosis = async (session_id: string, signal?: AbortSignal) => {
  const response = await axios.post(
    `${getApiUrl()}/intake/diagnose`,
    { session_id },
    { headers: authHeaders(), signal, timeout: 25000 }
  );
  return response.data;
};

export const fetchHistory = async (signal?: AbortSignal) => {
  // History now returns ONLY the logged-in user's records
  const response = await axios.get(`${getApiUrl()}/history`, { headers: authHeaders(), signal, timeout: 15000 });
  return response.data;
};

export const fetchAnalytics = async () => {
  const response = await axios.get(`${getApiUrl()}/analytics`, { headers: authHeaders() });
  return response.data;
};

export const clearHistory = async () => {
  const response = await axios.delete(`${getApiUrl()}/history`, { headers: authHeaders() });
  return response.data;
};

export const sendChatMessage = async (
  message: string,
  history: Array<{ role: string; content: string }>,
  language: string = "en",
  diagnosisContext: Record<string, string> = {},
  signal?: AbortSignal
) => {
  const response = await axios.post(
    `${getApiUrl()}/chat`,
    { message, history, language, diagnosis_context: diagnosisContext },
    { headers: authHeaders(), signal, timeout: 25000 }
  );
  return response.data;
};

export const getDiagnosisExplanation = async (
  disease: string,
  symptoms: string,
  age?: number,
  gender: string = "unknown",
  conditions: string = "none",
  allergies: string = "none",
  language: string = "en",
  signal?: AbortSignal
) => {
  try {
    const response = await axios.post(
      `${getApiUrl()}/diagnose/explain`,
      { disease, symptoms, age, gender, conditions, allergies, language },
      { headers: authHeaders(), timeout: 45000, signal }
    );
    return response.data;
  } catch (err) {
    console.warn("getDiagnosisExplanation error, returning fallback explanation:", err);
    return {
      summary: `Clinical assessment for ${disease}. Symptomatic monitoring, hydration, and physician evaluation advised if symptoms persist or escalate.`,
      causes: [
        "Localized inflammatory or infectious response matching reported symptoms",
        "Mucosal or tissue irritation secondary to viral or environmental exposure",
        "Temporary physiological strain or reactive inflammation"
      ],
      medicines: [
        {
          name: "Targeted Symptomatic Analgesic / Antipyretic",
          purpose: "Relieves localized pain, inflammation, and discomfort",
          timing: "Take as directed by doctor or package instructions with water"
        },
        {
          name: "Oral Hydration & Supportive Electrolytes",
          purpose: "Maintains optimal systemic balance and accelerates recovery",
          timing: "Sip continuously throughout the day"
        }
      ],
      lifestyle: [
        "Maintain adequate hydration with warm fluids and rest",
        "Apply warm or cold compress as appropriate for symptomatic comfort",
        "Avoid exposure to irritants, smoke, or sudden temperature extremes",
        "Monitor vital signs and temperature at home daily"
      ],
      when_to_seek_care: "Seek immediate medical care if fever exceeds 103°F (39.4°C), severe pain develops, sudden sensory loss occurs, or symptoms persist past 3–5 days.",
      severity: "moderate",
      disclaimer: "This is AI medical guidance, not a substitute for professional clinical care."
    };
  }
};


export const downloadPdfReport = async (reportData: Record<string, unknown>) => {
  const response = await axios.post(`${getApiUrl()}/generate_pdf`, reportData, {
    responseType: "blob",
    headers: authHeaders(),
  });
  return response.data;
};

export const triggerPdfDownload = async (
  reportData: Record<string, unknown>,
  filename = "Clinical_Report.pdf"
) => {
  const blob = await downloadPdfReport(reportData);
  const url = window.URL.createObjectURL(new Blob([blob], { type: "application/pdf" }));
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};

export const fetchSystemHealth = async () => {
  const response = await axios.get(`${getApiBaseUrl()}/health/ready`);
  return response.data;
};

export const fetchSystemMetrics = async () => {
  const response = await axios.get(`${getApiUrl()}/metrics`);
  return response.data;
};

export const correctLastConsultation = async (data: {
  disease: string;
  drug: string;
  dosage?: string;
  duration?: string;
  lifestyle?: string[];
  warnings?: string[];
  treatment_plan?: string[];
  when_to_seek_care?: string;
}) => {
  try {
    const response = await axios.patch(
      `${getApiUrl()}/consultation/correct`,
      data,
      { headers: authHeaders() }
    );
    return response.data;
  } catch (err) {
    // Non-fatal — log and continue
    console.warn("[correctLastConsultation] Failed to patch DB record:", err);
    return { updated: false };
  }
};

export const analyzeMedicalImage = async (data: {
  image_data: string;
  context?: string;
  image_type?: string;
}) => {
  const response = await axios.post(`${getApiUrl()}/vision/analyze`, data, {
    headers: authHeaders(),
  });
  return response.data;
};

export const evaluateVitals = async (vitals: Record<string, unknown>) => {
  const response = await axios.post(
    `${getApiUrl()}/vitals/evaluate`,
    { vitals },
    { headers: authHeaders() }
  );
  return response.data;
};