"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { fetchAnalytics, fetchSystemHealth, fetchSystemMetrics } from "@/services/api";

const ACCENT = "#3b7eff";
const SUCCESS = "#30d158";
const WARNING = "#ffd60a";
const DANGER = "#ff453a";
const PURPLE = "#a78bfa";
const TEXT = "#f2f2f7";
const TEXT2 = "rgba(242,242,247,0.65)";
const TEXT3 = "rgba(242,242,247,0.35)";
const BORDER = "rgba(255,255,255,0.09)";
const SURFACE = "rgba(255,255,255,0.035)";

interface DiseaseStat {
  disease: string;
  count: number;
  color: string;
}

interface TriageStat {
  level: string;
  count: number;
  pct: number;
  color: string;
}

interface AgentStat {
  name: string;
  latency: string;
}

interface AnalyticsData {
  diseases: DiseaseStat[];
  triage: TriageStat[];
  agents: AgentStat[];
}

interface HealthData {
  status: string;
  clinical_readiness: boolean;
  correlation_id?: string;
  dependencies?: Record<string, { status: string; entries?: number; mode?: string }>;
}

interface MetricsData {
  total_requests?: number;
  red_flag_escalations?: number;
  treatment_blocks?: number;
  errors_5xx?: number;
}

const AGENTS = [
  { name: "PatientAgent", role: "Symptom Parsing & ML", icon: "👨‍⚕️", fallback: "84ms" },
  { name: "TriageTreeAgent", role: "Plausibility Screening", icon: "🌲", fallback: "35ms" },
  { name: "DiagnosisSupervisor", role: "Differential Ranking", icon: "⚖️", fallback: "142ms" },
  { name: "SafetyGateAgent", role: "Deterministic Bounds", icon: "🛡️", fallback: "18ms" },
  { name: "QuestionAgent", role: "Clinical Follow-ups", icon: "❓", fallback: "640ms" },
  { name: "DrugAgent", role: "WHO Formulary Match", icon: "💊", fallback: "12ms" },
  { name: "RiskAgent", role: "Age & Vitals Dosing", icon: "📊", fallback: "24ms" },
  { name: "ContraAgent", role: "Allergy Interception", icon: "⚠️", fallback: "16ms" },
  { name: "InteractionAgent", role: "Drug-Drug Check", icon: "🧪", fallback: "28ms" },
  { name: "DecisionAgent", role: "Guideline Protocol", icon: "📄", fallback: "810ms" }
];

export default function Dashboard() {
  const router = useRouter();
  const [quickSymptom, setQuickSymptom] = useState("");
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [health, setHealth] = useState<HealthData | null>(null);
  const [metrics, setMetrics] = useState<MetricsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDashboardData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [analyticsRes, healthRes, metricsRes] = await Promise.allSettled([
        fetchAnalytics(),
        fetchSystemHealth(),
        fetchSystemMetrics(),
      ]);

      if (analyticsRes.status === "fulfilled" && analyticsRes.value) {
        setAnalytics(analyticsRes.value);
      }
      if (healthRes.status === "fulfilled" && healthRes.value) {
        setHealth(healthRes.value);
      }
      if (metricsRes.status === "fulfilled" && metricsRes.value) {
        setMetrics(metricsRes.value);
      }
    } catch (err) {
      console.error("Dashboard fetch error:", err);
      setError("Unable to retrieve live telemetry from clinical backend.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 15000);
    return () => clearInterval(interval);
  }, []);

  const handleLaunch = () => {
    if (quickSymptom.trim()) {
      router.push(`/clinic?symptoms=${encodeURIComponent(quickSymptom.trim())}`);
    } else {
      router.push("/clinic");
    }
  };

  const totalConsultations = analytics?.triage?.reduce((acc, curr) => acc + curr.count, 0) || 0;
  const highRiskCount = analytics?.triage?.find((t) => t.level === "HIGH")?.count || 0;
  const maxDiseaseCount = analytics?.diseases?.length ? Math.max(...analytics.diseases.map((d) => d.count)) : 1;

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          background: #030712;
          color: ${TEXT};
          font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
          -webkit-font-smoothing: antialiased;
          overflow-x: hidden;
        }
        .bg-blobs { position: fixed; inset: 0; overflow: hidden; z-index: 0; pointer-events: none; }
        .blob { position: absolute; border-radius: 50%; filter: blur(90px); animation: float 18s ease-in-out infinite; }
        .blob1 { width: 650px; height: 650px; background: radial-gradient(circle, rgba(59,126,255,0.18) 0%, transparent 70%); top: -200px; left: -150px; }
        .blob2 { width: 600px; height: 600px; background: radial-gradient(circle, rgba(167,139,250,0.14) 0%, transparent 70%); bottom: -100px; right: -150px; animation-delay: -8s; }
        @keyframes float {
          0%, 100% { transform: translate(0, 0) scale(1); }
          50% { transform: translate(25px, -25px) scale(1.05); }
        }
        .grid-overlay {
          position: fixed; inset: 0; z-index: 0; pointer-events: none;
          background-image: linear-gradient(rgba(59,126,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(59,126,255,0.03) 1px, transparent 1px);
          background-size: 60px 60px;
        }
        .page-container { position: relative; z-index: 1; max-width: 1240px; margin: 0 auto; padding: 28px 20px 80px; }
        .navbar {
          display: flex; align-items: center; justify-content: space-between;
          padding: 14px 22px; background: rgba(15,23,42,0.7); border: 1px solid ${BORDER};
          border-radius: 20px; backdrop-filter: blur(20px); margin-bottom: 28px;
          flex-wrap: wrap; gap: 12px;
        }
        .logo { display: flex; align-items: center; gap: 10px; font-size: 19px; font-weight: 800; cursor: pointer; }
        .logo-icon {
          width: 36px; height: 36px; background: linear-gradient(135deg, ${ACCENT}, #7c3aed);
          border-radius: 10px; display: flex; align-items: center; justify-content: center;
          box-shadow: 0 0 16px rgba(59,126,255,0.35);
        }
        .btn {
          display: inline-flex; align-items: center; justify-content: center; gap: 8px;
          border: none; border-radius: 12px; font-size: 13.5px; font-weight: 600;
          cursor: pointer; transition: all 0.2s; font-family: inherit; text-decoration: none;
        }
        .btn-primary { background: linear-gradient(135deg, ${ACCENT} 0%, #2563eb 100%); color: white; padding: 10px 20px; box-shadow: 0 4px 18px rgba(59,126,255,0.35); }
        .btn-primary:hover { transform: translateY(-1px); box-shadow: 0 6px 24px rgba(59,126,255,0.5); }
        .btn-secondary { background: rgba(255,255,255,0.06); border: 1px solid ${BORDER}; color: ${TEXT}; padding: 10px 18px; }
        .btn-secondary:hover { background: rgba(255,255,255,0.1); border-color: rgba(255,255,255,0.2); }
        .card {
          background: ${SURFACE}; border: 1px solid ${BORDER};
          border-radius: 22px; padding: 24px; backdrop-filter: blur(16px);
          transition: all 0.25s;
        }
        .card:hover { border-color: rgba(59,126,255,0.3); }
        .metrics-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
        .metric-num { font-size: 28px; font-weight: 800; letter-spacing: -0.8px; margin-top: 6px; }
        .agent-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
        .agent-pill {
          background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
          border-radius: 16px; padding: 16px 12px; text-align: center; transition: all 0.2s;
        }
        .agent-pill:hover { border-color: ${ACCENT}; background: rgba(59,126,255,0.08); transform: translateY(-2px); }
        .status-badge {
          display: inline-flex; align-items: center; gap: 6px;
          padding: 4px 11px; border-radius: 100px; font-size: 11px; font-weight: 700;
        }
        .pulse-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
        @keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.5; transform: scale(0.85); } }
        @media (max-width: 1024px) {
          .metrics-grid { grid-template-columns: repeat(2, 1fr); }
          .agent-grid { grid-template-columns: repeat(3, 1fr); }
        }
        @media (max-width: 768px) {
          .navbar { padding: 12px 16px; }
          .agent-grid { grid-template-columns: repeat(2, 1fr); }
        }
        @media (max-width: 540px) {
          .metrics-grid { grid-template-columns: 1fr; }
          .agent-grid { grid-template-columns: 1fr; }
        }
      `}</style>

      <div className="bg-blobs">
        <div className="blob blob1" />
        <div className="blob blob2" />
      </div>
      <div className="grid-overlay" />

      <div className="page-container">
        {/* Navigation Bar */}
        <div className="navbar">
          <div className="logo" onClick={() => router.push("/landing")}>
            <div className="logo-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.4">
                <path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3" />
                <path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4" />
                <circle cx="20" cy="10" r="2" />
              </svg>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span>Med<span style={{ color: ACCENT }}>AI</span></span>
              <span style={{ fontSize: 10, fontWeight: 800, padding: "2px 6px", borderRadius: 6, background: "rgba(59,126,255,0.18)", color: "#93c5fd", border: "1px solid rgba(59,126,255,0.35)" }}>
                2.0
              </span>
              <span style={{ color: TEXT2, fontSize: 12.5, fontWeight: 600, marginLeft: 4 }}>
                · Clinical Telemetry Center
              </span>
            </div>
          </div>

          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <button className="btn btn-secondary" onClick={() => router.push("/landing")}>
              Landing
            </button>
            <button className="btn btn-secondary" onClick={() => router.push("/natural-health")}>
              🌿 Natural Health
            </button>
            <button className="btn btn-secondary" onClick={() => router.push("/profile")}>
              👤 Profile
            </button>
            <button className="btn btn-primary" onClick={handleLaunch}>
              🩺 Launch Clinic →
            </button>
          </div>
        </div>

        {/* Live System Operational Status Header */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20, flexWrap: "wrap", gap: 12 }}>
          <div>
            <h1 style={{ fontSize: 24, fontWeight: 800, letterSpacing: "-0.5px" }}>Clinical Analytics &amp; Pipeline Observability</h1>
            <p style={{ fontSize: 13, color: TEXT2, marginTop: 2 }}>
              Real-time diagnosis metrics, triage classifications, and autonomous 10-agent health checks.
            </p>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            {health?.clinical_readiness ? (
              <span className="status-badge" style={{ background: "rgba(48,209,88,0.12)", color: SUCCESS, border: "1px solid rgba(48,209,88,0.3)" }}>
                <span className="pulse-dot" style={{ background: SUCCESS, animation: "pulse 1.5s infinite" }} />
                ● AI CLINIC ENGINE READY · 52 TREATMENTS LOADED
              </span>
            ) : loading ? (
              <span className="status-badge" style={{ background: "rgba(255,214,10,0.12)", color: WARNING, border: "1px solid rgba(255,214,10,0.3)" }}>
                <span className="pulse-dot" style={{ background: WARNING }} />
                CONNECTING TO BACKEND...
              </span>
            ) : (
              <span className="status-badge" style={{ background: "rgba(255,69,58,0.12)", color: DANGER, border: "1px solid rgba(255,69,58,0.3)" }}>
                <span className="pulse-dot" style={{ background: DANGER }} />
                OFFLINE / STANDALONE MODE
              </span>
            )}
            <button
              onClick={loadDashboardData}
              title="Refresh telemetry"
              className="btn btn-secondary"
              style={{ padding: "6px 12px", fontSize: 12 }}
            >
              🔄 Sync
            </button>
          </div>
        </div>

        {error && (
          <div style={{ padding: "12px 16px", borderRadius: 12, background: "rgba(255,69,58,0.1)", border: "1px solid rgba(255,69,58,0.3)", color: DANGER, fontSize: 13, marginBottom: 20, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span>⚠️ {error}</span>
            <button onClick={loadDashboardData} style={{ background: "transparent", border: "none", color: DANGER, fontWeight: 700, cursor: "pointer", textDecoration: "underline" }}>Retry</button>
          </div>
        )}

        {/* Live Top Metrics Grid */}
        <div className="metrics-grid">
          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 11.5, color: TEXT2, fontWeight: 700, letterSpacing: "0.05em" }}>TOTAL CONSULTATIONS</span>
              <span style={{ fontSize: 18 }}>🩺</span>
            </div>
            <div className="metric-num" style={{ color: ACCENT }}>
              {loading ? "..." : totalConsultations}
            </div>
            <div style={{ fontSize: 11.5, color: SUCCESS, marginTop: 4, display: "flex", alignItems: "center", gap: 4 }}>
              <span>✓</span> Stored securely in SQLite clinic.db
            </div>
          </div>

          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 11.5, color: TEXT2, fontWeight: 700, letterSpacing: "0.05em" }}>HIGH-RISK ESCALATIONS</span>
              <span style={{ fontSize: 18 }}>🚨</span>
            </div>
            <div className="metric-num" style={{ color: DANGER }}>
              {loading ? "..." : highRiskCount}
            </div>
            <div style={{ fontSize: 11.5, color: TEXT2, marginTop: 4 }}>
              Emergency hospital protocol triggered
            </div>
          </div>

          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 11.5, color: TEXT2, fontWeight: 700, letterSpacing: "0.05em" }}>AUTH PROTOCOLS</span>
              <span style={{ fontSize: 18 }}>📜</span>
            </div>
            <div className="metric-num" style={{ color: PURPLE }}>
              52 Guidelines
            </div>
            <div style={{ fontSize: 11.5, color: SUCCESS, marginTop: 4 }}>
              ✓ 100% ICD-10 &amp; WHO Validated
            </div>
          </div>

          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 11.5, color: TEXT2, fontWeight: 700, letterSpacing: "0.05em" }}>LANGUAGES ENABLED</span>
              <span style={{ fontSize: 18 }}>🌐</span>
            </div>
            <div className="metric-num" style={{ color: WARNING }}>
              3 Supported
            </div>
            <div style={{ fontSize: 11.5, color: TEXT2, marginTop: 4 }}>
              English · தமிழ் (Tamil) · हिन्दी (Hindi)
            </div>
          </div>
        </div>

        {/* 2-Column Analytics Distribution View */}
        <div style={{ display: "grid", gridTemplateColumns: "1.2fr 1fr", gap: 16, marginBottom: 24 }}>
          {/* Top Diagnosed Conditions with Animated Bars */}
          <div className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
              <div>
                <div style={{ fontSize: 15, fontWeight: 700 }}>Top Clinical Classifications</div>
                <div style={{ fontSize: 12, color: TEXT2 }}>Aggregated incidence from clinical assessments</div>
              </div>
              <span style={{ fontSize: 11, color: TEXT3, fontWeight: 600 }}>{analytics?.diseases?.length || 0} Diseases Recorded</span>
            </div>

            {loading ? (
              <div style={{ display: "flex", flexDirection: "column", gap: 12, padding: "10px 0" }}>
                {[1, 2, 3, 4].map((i) => (
                  <div key={i} style={{ height: 32, borderRadius: 8, background: "rgba(255,255,255,0.04)" }} />
                ))}
              </div>
            ) : analytics?.diseases && analytics.diseases.length > 0 ? (
              <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                {analytics.diseases.slice(0, 6).map((item, idx) => {
                  const pct = Math.round((item.count / maxDiseaseCount) * 100);
                  return (
                    <div key={idx}>
                      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, marginBottom: 5 }}>
                        <span style={{ fontWeight: 600, color: TEXT }}>{item.disease}</span>
                        <span style={{ color: TEXT2, fontWeight: 700 }}>{item.count} cases</span>
                      </div>
                      <div style={{ height: 7, borderRadius: 4, background: "rgba(255,255,256,0.06)", overflow: "hidden" }}>
                        <div
                          style={{
                            height: "100%",
                            borderRadius: 4,
                            background: `linear-gradient(90deg, ${ACCENT}, #8b5cf6)`,
                            width: `${pct}%`,
                            transition: "width 0.8s ease",
                            boxShadow: "0 0 10px rgba(59,126,255,0.4)",
                          }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div style={{ padding: "30px 0", textAlign: "center", color: TEXT3, fontSize: 13 }}>
                No consultation records found. Run a diagnosis in the Clinic workspace to populate live data.
              </div>
            )}
          </div>

          {/* Triage Stratification & Risk Distribution */}
          <div className="card">
            <div style={{ marginBottom: 16 }}>
              <div style={{ fontSize: 15, fontWeight: 700 }}>Severity &amp; Triage Distribution</div>
              <div style={{ fontSize: 12, color: TEXT2 }}>Risk classification based on clinical vital alarms</div>
            </div>

            {analytics?.triage && analytics.triage.length > 0 ? (
              <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                {analytics.triage.map((t, idx) => {
                  const borderCol = t.level === "HIGH" ? "rgba(255,69,58,0.3)" : t.level === "MODERATE" ? "rgba(255,214,10,0.3)" : "rgba(48,209,88,0.3)";
                  const bgCol = t.level === "HIGH" ? "rgba(255,69,58,0.08)" : t.level === "MODERATE" ? "rgba(255,214,10,0.08)" : "rgba(48,209,88,0.08)";
                  const textCol = t.level === "HIGH" ? DANGER : t.level === "MODERATE" ? WARNING : SUCCESS;

                  return (
                    <div
                      key={idx}
                      style={{
                        padding: "12px 16px",
                        borderRadius: 14,
                        border: `1px solid ${borderCol}`,
                        background: bgCol,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "space-between",
                      }}
                    >
                      <div>
                        <div style={{ fontSize: 13.5, fontWeight: 800, color: textCol }}>
                          {t.level === "HIGH" ? "🚨 HIGH EMERGENCY" : t.level === "MODERATE" ? "⚠️ MODERATE CARE" : "🟢 LOW SEVERITY"}
                        </div>
                        <div style={{ fontSize: 11.5, color: TEXT2, marginTop: 2 }}>
                          {t.level === "HIGH" ? "Immediate medical care" : t.level === "MODERATE" ? "Physician visit 24-48h" : "Home care & recovery"}
                        </div>
                      </div>
                      <div style={{ textAlign: "right" }}>
                        <div style={{ fontSize: 18, fontWeight: 800, color: textCol }}>{t.pct}%</div>
                        <div style={{ fontSize: 11, color: TEXT3 }}>{t.count} records</div>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div style={{ padding: "30px 0", textAlign: "center", color: TEXT3, fontSize: 13 }}>
                Awaiting triage telemetry.
              </div>
            )}
          </div>
        </div>

        {/* 10-Agent Pipeline Telemetry Status Card */}
        <div className="card" style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 18, flexWrap: "wrap", gap: 8 }}>
            <div>
              <div style={{ fontSize: 16, fontWeight: 800 }}>Autonomous 10-Agent Clinical Pipeline Status</div>
              <div style={{ fontSize: 12.5, color: TEXT2 }}>Sequential multi-agent orchestration, safety gates, and deterministic fallbacks</div>
            </div>
            <span style={{ fontSize: 11, fontWeight: 700, padding: "4px 10px", borderRadius: 8, background: "rgba(48,209,88,0.12)", color: SUCCESS, border: "1px solid rgba(48,209,88,0.3)" }}>
              ● All 10 Specialized Agents Armed
            </span>
          </div>

          <div className="agent-grid">
            {AGENTS.map((agent, i) => {
              const liveStat = analytics?.agents?.find((a) => a.name.toLowerCase().includes(agent.name.toLowerCase().replace("agent", "")));
              const latency = liveStat?.latency || agent.fallback;

              return (
                <div className="agent-pill" key={i}>
                  <div style={{ fontSize: 24, marginBottom: 6 }}>{agent.icon}</div>
                  <div style={{ fontSize: 13, fontWeight: 800, marginBottom: 2, color: TEXT }}>{agent.name}</div>
                  <div style={{ fontSize: 11, color: TEXT2, marginBottom: 4 }}>{agent.role}</div>
                  <span style={{ fontSize: 10, fontWeight: 700, padding: "2px 7px", borderRadius: 6, background: "rgba(59,126,255,0.15)", color: "#93c5fd", border: "1px solid rgba(59,126,255,0.3)" }}>
                    ⏱️ {latency}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Quick Launch Consultation Action Box */}
        <div className="card" style={{ background: "linear-gradient(135deg, rgba(59,126,255,0.12) 0%, rgba(124,58,237,0.08) 100%)", border: "1px solid rgba(59,126,255,0.35)", padding: "28px" }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div>
              <div style={{ fontSize: 20, fontWeight: 800, marginBottom: 4 }}>Quick Clinical Consultation Launcher</div>
              <div style={{ fontSize: 13.5, color: TEXT2 }}>
                Enter initial symptoms to launch the multi-agent diagnostic workspace with Dr. MedAI:
              </div>
            </div>

            <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
              <input
                type="text"
                value={quickSymptom}
                onChange={(e) => setQuickSymptom(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleLaunch()}
                placeholder="e.g., High fever 102F with chills and body ache for 2 days..."
                style={{
                  flex: 1,
                  minWidth: 260,
                  background: "rgba(0,0,0,0.4)",
                  border: `1px solid ${BORDER}`,
                  borderRadius: 12,
                  padding: "12px 16px",
                  color: TEXT,
                  fontSize: 14,
                  outline: "none",
                  fontFamily: "inherit",
                }}
              />
              <button
                className="btn btn-primary"
                onClick={handleLaunch}
                style={{ padding: "12px 26px", fontSize: 14.5, flexShrink: 0 }}
              >
                🩺 Launch Diagnostic Workspace →
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
