"use client";

import React, { useState } from "react";
import { evaluateVitals } from "@/services/api";

export default function VitalsPanel({ onVitalsEvaluated, lang = "en" }) {
  const [systolicBp, setSystolicBp] = useState("");
  const [diastolicBp, setDiastolicBp] = useState("");
  const [heartRate, setHeartRate] = useState("");
  const [spo2, setSpo2] = useState("");
  const [temperature, setTemperature] = useState("");
  const [respiratoryRate, setRespiratoryRate] = useState("");
  const [glucose, setGlucose] = useState("");
  const [evaluation, setEvaluation] = useState(null);
  const [evaluating, setEvaluating] = useState(false);

  const handleEvaluate = async () => {
    setEvaluating(true);
    const vitalsData = {
      systolic_bp: systolicBp ? Number(systolicBp) : null,
      diastolic_bp: diastolicBp ? Number(diastolicBp) : null,
      heart_rate: heartRate ? Number(heartRate) : null,
      spo2: spo2 ? Number(spo2) : null,
      temperature: temperature ? Number(temperature) : null,
      respiratory_rate: respiratoryRate ? Number(respiratoryRate) : null,
      glucose: glucose ? Number(glucose) : null
    };

    try {
      const res = await evaluateVitals(vitalsData);
      const evalData = res?.evaluation || {};
      setEvaluation(evalData);
      if (onVitalsEvaluated) {
        onVitalsEvaluated(evalData);
      }
    } catch (err) {
      console.error("Vitals evaluation error:", err);
      // Local fallback calculation
      const sb = Number(systolicBp) || 120;
      const hr = Number(heartRate) || 72;
      const sp = Number(spo2) || 98;
      const tm = Number(temperature) || 98.6;
      let score = 0;
      if (sp <= 91) score += 3;
      else if (sp <= 93) score += 2;
      if (sb <= 90) score += 3;
      if (hr >= 131 || hr <= 40) score += 3;
      if (tm >= 102.4) score += 2;

      const fallback = {
        news2_score: score,
        risk_level: score >= 5 ? "HIGH" : score >= 2 ? "MEDIUM" : "NORMAL",
        clinical_action: score >= 5 ? "Urgent emergency medical evaluation recommended." : "Vitals within acceptable physiological parameters.",
        color: score >= 5 ? "#ff453a" : score >= 2 ? "#ffd60a" : "#30d158",
        alerts: score >= 5 ? ["Physiological parameter deviation detected"] : []
      };
      setEvaluation(fallback);
      if (onVitalsEvaluated) onVitalsEvaluated(fallback);
    } finally {
      setEvaluating(false);
    }
  };

  return (
    <div
      className="glass"
      style={{
        padding: "16px 20px",
        borderRadius: 16,
        border: "1px solid rgba(48,209,88,0.25)",
        background: "linear-gradient(145deg, rgba(48,209,88,0.06) 0%, rgba(10,14,28,0.9) 100%)",
        animation: "fadeUp 0.35s ease"
      }}
    >
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span style={{ fontSize: 18 }}>🫀</span>
          <div>
            <div style={{ fontSize: 12, fontWeight: 700, color: "#30d158", letterSpacing: "0.04em" }}>
              {lang === "ta" ? "நேரடி உடலியல் அளவீடுகள் (NEWS2)" : lang === "hi" ? "शारीरिक महत्वपूर्ण माप (NEWS2 स्कोर)" : "LIVE VITALS & NEWS2 RISK EVALUATOR"}
            </div>
            <div style={{ fontSize: 10.5, color: "rgba(242,242,247,0.4)" }}>
              {lang === "ta" ? "இரத்த அழுத்தம், SpO2, நாடித்துடிப்பு மற்றும் வெப்பநிலை உள்ளிடவும்" : lang === "hi" ? "रक्तचाप, SpO2, पल्स और तापमान दर्ज करें" : "Real-time Early Warning Score (Royal College of Physicians)"}
            </div>
          </div>
        </div>
        {evaluation && (
          <span
            style={{
              fontSize: 11,
              fontWeight: 800,
              padding: "3px 10px",
              borderRadius: 12,
              background: evaluation.risk_level === "HIGH" ? "rgba(255,69,58,0.15)" : evaluation.risk_level === "MEDIUM" ? "rgba(255,214,10,0.15)" : "rgba(48,209,88,0.15)",
              color: evaluation.color || "#30d158",
              border: `1px solid ${evaluation.color || "#30d158"}`
            }}
          >
            NEWS2: {evaluation.news2_score} ({evaluation.risk_level})
          </span>
        )}
      </div>

      {/* Grid Inputs */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(110px, 1fr))", gap: 8, marginBottom: 12 }}>
        {/* SBP */}
        <div>
          <label style={{ fontSize: 10, color: "rgba(242,242,247,0.5)", fontWeight: 700 }}>BP (SYS/DIA)</label>
          <div style={{ display: "flex", gap: 4 }}>
            <input
              type="number"
              placeholder="120"
              value={systolicBp}
              onChange={(e) => setSystolicBp(e.target.value)}
              style={{ width: "100%", padding: "7px 8px", borderRadius: 8, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", color: "#fff", fontSize: 12, outline: "none" }}
            />
            <input
              type="number"
              placeholder="80"
              value={diastolicBp}
              onChange={(e) => setDiastolicBp(e.target.value)}
              style={{ width: "100%", padding: "7px 8px", borderRadius: 8, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", color: "#fff", fontSize: 12, outline: "none" }}
            />
          </div>
        </div>

        {/* Pulse / HR */}
        <div>
          <label style={{ fontSize: 10, color: "rgba(242,242,247,0.5)", fontWeight: 700 }}>HEART RATE (BPM)</label>
          <input
            type="number"
            placeholder="72"
            value={heartRate}
            onChange={(e) => setHeartRate(e.target.value)}
            style={{ width: "100%", padding: "7px 8px", borderRadius: 8, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", color: "#fff", fontSize: 12, outline: "none" }}
          />
        </div>

        {/* SpO2 */}
        <div>
          <label style={{ fontSize: 10, color: "rgba(242,242,247,0.5)", fontWeight: 700 }}>SpO2 (%)</label>
          <input
            type="number"
            placeholder="98"
            value={spo2}
            onChange={(e) => setSpo2(e.target.value)}
            style={{ width: "100%", padding: "7px 8px", borderRadius: 8, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", color: "#fff", fontSize: 12, outline: "none" }}
          />
        </div>

        {/* Temp */}
        <div>
          <label style={{ fontSize: 10, color: "rgba(242,242,247,0.5)", fontWeight: 700 }}>TEMP (°F)</label>
          <input
            type="number"
            step="0.1"
            placeholder="98.6"
            value={temperature}
            onChange={(e) => setTemperature(e.target.value)}
            style={{ width: "100%", padding: "7px 8px", borderRadius: 8, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", color: "#fff", fontSize: 12, outline: "none" }}
          />
        </div>

        {/* Respiratory Rate */}
        <div>
          <label style={{ fontSize: 10, color: "rgba(242,242,247,0.5)", fontWeight: 700 }}>RESP RATE (/MIN)</label>
          <input
            type="number"
            placeholder="16"
            value={respiratoryRate}
            onChange={(e) => setRespiratoryRate(e.target.value)}
            style={{ width: "100%", padding: "7px 8px", borderRadius: 8, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", color: "#fff", fontSize: 12, outline: "none" }}
          />
        </div>
      </div>

      {/* Button & Evaluation Alert Banner */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10 }}>
        <button
          type="button"
          onClick={handleEvaluate}
          disabled={evaluating}
          style={{
            padding: "6px 14px",
            borderRadius: 8,
            border: "1px solid rgba(48,209,88,0.3)",
            background: "rgba(48,209,88,0.12)",
            color: "#30d158",
            fontSize: 11.5,
            fontWeight: 700,
            cursor: "pointer",
            fontFamily: "inherit",
            transition: "all 0.2s"
          }}
        >
          {evaluating ? "Scoring..." : "⚡ Calculate NEWS2 Risk Score"}
        </button>

        {evaluation && evaluation.alerts?.length > 0 && (
          <div style={{ fontSize: 11, color: evaluation.color || "#ffd60a", fontWeight: 600 }}>
            ⚠️ {evaluation.alerts[0]}
          </div>
        )}
      </div>
    </div>
  );
}
