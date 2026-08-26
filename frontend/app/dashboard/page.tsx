"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const ACCENT = "#3b7eff";
const SUCCESS = "#30d158";
const WARNING = "#ffd60a";
const PURPLE = "#a78bfa";
const TEXT = "#f2f2f7";
const TEXT2 = "rgba(242,242,247,0.65)";
const TEXT3 = "rgba(242,242,247,0.35)";
const BORDER = "rgba(255,255,255,0.09)";
const SURFACE = "rgba(255,255,255,0.035)";

const css = `
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  background: #030712;
  color: ${TEXT};
  font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
  -webkit-font-smoothing: antialiased;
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

.page-container { position: relative; z-index: 1; max-width: 1200px; margin: 0 auto; padding: 32px 24px 80px; }

.navbar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 24px; background: rgba(15,23,42,0.6); border: 1px solid ${BORDER};
  border-radius: 20px; backdrop-filter: blur(20px); margin-bottom: 32px;
}

.logo { display: flex; align-items: center; gap: 10px; font-size: 19px; font-weight: 800; }
.logo-icon {
  width: 36px; height: 36px; background: linear-gradient(135deg, ${ACCENT}, #7c3aed);
  border-radius: 10px; display: flex; align-items: center; justify-content: center;
}

.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  border: none; border-radius: 12px; font-size: 13.5px; font-weight: 600;
  cursor: pointer; transition: all 0.2s; font-family: inherit;
}
.btn-primary { background: ${ACCENT}; color: white; padding: 10px 20px; box-shadow: 0 4px 18px rgba(59,126,255,0.35); }
.btn-primary:hover { background: #2563eb; transform: translateY(-1px); }
.btn-secondary { background: rgba(255,255,255,0.06); border: 1px solid ${BORDER}; color: ${TEXT}; padding: 10px 18px; }
.btn-secondary:hover { background: rgba(255,255,255,0.1); }

.card {
  background: ${SURFACE}; border: 1px solid ${BORDER};
  border-radius: 22px; padding: 26px; backdrop-filter: blur(16px);
  transition: all 0.25s;
}
.card:hover { border-color: rgba(59,126,255,0.3); }

.metrics-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
.metric-num { font-size: 30px; font-weight: 800; letter-spacing: -0.8px; margin-top: 6px; }

.agent-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
.agent-pill {
  background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
  border-radius: 16px; padding: 16px 12px; text-align: center;
}
.agent-pill:hover { border-color: ${ACCENT}; background: rgba(59,126,255,0.06); }

@media (max-width: 900px) {
  .metrics-grid { grid-template-columns: 1fr 1fr; }
  .agent-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 600px) {
  .metrics-grid { grid-template-columns: 1fr; }
}
`;

const AGENTS = [
  { name: "Intake Agent", icon: "👨‍⚕️", status: "Active · 100%" },
  { name: "Symptom Vectorizer", icon: "🧬", status: "TF-IDF · Online" },
  { name: "Triage Tree", icon: "🌲", status: "Plausibility Check" },
  { name: "Severity Agent", icon: "🚨", status: "Triage Scored" },
  { name: "Supervisor Ranker", icon: "⚖️", status: "Primary Select" },
  { name: "Drug Selection", icon: "💊", status: "WHO Formulary" },
  { name: "Risk Assessment", icon: "📊", status: "Age Adjustment" },
  { name: "Contraindication", icon: "🛡️", status: "Allergy Safe" },
  { name: "Lab Test Engine", icon: "🧪", status: "Selective Orders" },
  { name: "Report Generator", icon: "📄", status: "PDF Export" }
];

export default function Dashboard() {
  const router = useRouter();
  const [quickSymptom, setQuickSymptom] = useState("");

  const handleLaunch = () => {
    router.push("/clinic");
  };

  return (
    <>
      <style>{css}</style>
      <div className="bg-blobs">
        <div className="blob blob1" />
        <div className="blob blob2" />
      </div>
      <div className="grid-overlay" />

      <div className="page-container">
        {/* Navbar */}
        <div className="navbar">
          <div className="logo">
            <div className="logo-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.4"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span>Med<span style={{ color: ACCENT }}>AI</span></span>
              <span style={{ fontSize: 10, fontWeight: 800, padding: "2px 6px", borderRadius: 6, background: "rgba(59,126,255,0.18)", color: "#93c5fd", border: "1px solid rgba(59,126,255,0.35)" }}>
                2.0
              </span>
              <span style={{ color: TEXT2, fontSize: 12.5, fontWeight: 600, marginLeft: 4 }}>
                · Clinical Intelligence Dashboard
              </span>
            </div>
          </div>

          <div style={{ display: "flex", gap: 10 }}>
            <button className="btn btn-secondary" onClick={() => router.push("/landing")}>
              Landing Page
            </button>
            <button className="btn btn-secondary" onClick={() => router.push("/profile")}>
              Profile
            </button>
            <button className="btn btn-primary" onClick={handleLaunch}>
              🩺 Launch Clinic →
            </button>
          </div>
        </div>

        {/* Metrics Grid */}
        <div className="metrics-grid">
          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 12, color: TEXT2, fontWeight: 600 }}>CLINICAL COVERAGE</span>
              <span style={{ fontSize: 18 }}>🏥</span>
            </div>
            <div className="metric-num" style={{ color: ACCENT }}>50+ Diseases</div>
            <div style={{ fontSize: 12, color: SUCCESS, marginTop: 4 }}>✓ 100% ICD-10 Mapped</div>
          </div>

          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 12, color: TEXT2, fontWeight: 600 }}>AI PIPELINE AGENTS</span>
              <span style={{ fontSize: 18 }}>🤖</span>
            </div>
            <div className="metric-num" style={{ color: PURPLE }}>10 Agents</div>
            <div style={{ fontSize: 12, color: SUCCESS, marginTop: 4 }}>✓ Collaborative Pipeline</div>
          </div>

          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 12, color: TEXT2, fontWeight: 600 }}>PRECISION DOSING</span>
              <span style={{ fontSize: 18 }}>💊</span>
            </div>
            <div className="metric-num" style={{ color: SUCCESS }}>2–3 Days</div>
            <div style={{ fontSize: 12, color: TEXT2, marginTop: 4 }}>Standardized Durations</div>
          </div>

          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 12, color: TEXT2, fontWeight: 600 }}>LANGUAGES SUPPORTED</span>
              <span style={{ fontSize: 18 }}>🌐</span>
            </div>
            <div className="metric-num" style={{ color: WARNING }}>3 Languages</div>
            <div style={{ fontSize: 12, color: TEXT2, marginTop: 4 }}>English · தமிழ் · हिन्दी</div>
          </div>
        </div>

        {/* 10-Agent Status Card */}
        <div className="card" style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 18 }}>
            <div>
              <div style={{ fontSize: 16, fontWeight: 700 }}>Autonomous 10-Agent Clinical Architecture</div>
              <div style={{ fontSize: 12.5, color: TEXT2 }}>Real-time agentic reasoning, cross-validation, and safety screening</div>
            </div>
            <span style={{ fontSize: 11, fontWeight: 700, padding: "4px 10px", borderRadius: 8, background: "rgba(48,209,88,0.12)", color: SUCCESS, border: "1px solid rgba(48,209,88,0.3)" }}>
              ● All Systems Operational
            </span>
          </div>

          <div className="agent-grid">
            {AGENTS.map((a, i) => (
              <div className="agent-pill" key={i}>
                <div style={{ fontSize: 24, marginBottom: 6 }}>{a.icon}</div>
                <div style={{ fontSize: 13, fontWeight: 700, marginBottom: 2 }}>{a.name}</div>
                <div style={{ fontSize: 11, color: TEXT2 }}>{a.status}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Quick Launch Consultation Action Box */}
        <div className="card" style={{ background: "linear-gradient(135deg, rgba(59,126,255,0.12) 0%, rgba(124,58,237,0.08) 100%)", border: "1px solid rgba(59,126,255,0.3)" }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 16 }}>
            <div>
              <div style={{ fontSize: 20, fontWeight: 800, marginBottom: 4 }}>Ready to Start a Patient Consultation?</div>
              <div style={{ fontSize: 14, color: TEXT2 }}>
                Full multi-agent diagnosis with Dr. MedAI interactive inquiry, selective blood tests, and downloadable clinical PDF reports.
              </div>
            </div>
            <button className="btn btn-primary" onClick={handleLaunch} style={{ padding: "12px 26px", fontSize: 14.5 }}>
              🩺 Open Clinic Workspace →
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
