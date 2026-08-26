"use client";

import React, { useState } from "react";

export default function MedTracker({ drugName = "Paracetamol", dosage = "500mg", lang = "en" }) {
  const [activeDay, setActiveDay] = useState(1);
  const [dosesTaken, setDosesTaken] = useState({
    morning: true,
    afternoon: false,
    night: false
  });
  const [recoveryRating, setRecoveryRating] = useState(70);

  const toggleDose = (period) => {
    setDosesTaken((prev) => ({ ...prev, [period]: !prev[period] }));
  };

  return (
    <div
      className="glass"
      style={{
        padding: "18px 22px",
        borderRadius: 16,
        border: "1px solid rgba(59,126,255,0.25)",
        background: "linear-gradient(145deg, rgba(59,126,255,0.05) 0%, rgba(10,14,28,0.9) 100%)",
        animation: "fadeUp 0.35s ease"
      }}
    >
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span style={{ fontSize: 18 }}>📅</span>
          <div>
            <div style={{ fontSize: 12, fontWeight: 700, color: "#3b7eff", letterSpacing: "0.04em" }}>
              {lang === "ta" ? "நீண்ட கால மீட்பு & மருந்து கண்காணிப்பு" : lang === "hi" ? "दीर्घकालिक सुधार और दवा ट्रैकर" : "LONGITUDINAL RECOVERY & MEDICATION ADHERENCE TRACKER"}
            </div>
            <div style={{ fontSize: 10.5, color: "rgba(242,242,247,0.4)" }}>
              {lang === "ta" ? "மருந்து உட்கொள்ளலை சரிபார்த்து தினசரி முன்னேற்றத்தை கண்காணிக்கவும்" : lang === "hi" ? "दवा की खुराक और दैनिक सुधार की निगरानी करें" : "Track Day 1, Day 3 & Day 7 recovery milestones and daily doses"}
            </div>
          </div>
        </div>
        {/* Milestone day pills */}
        <div style={{ display: "flex", gap: 6 }}>
          {[1, 3, 7].map((d) => (
            <button
              key={d}
              onClick={() => setActiveDay(d)}
              style={{
                padding: "3px 10px",
                borderRadius: 10,
                border: activeDay === d ? "1px solid #3b7eff" : "1px solid rgba(255,255,255,0.08)",
                background: activeDay === d ? "rgba(59,126,255,0.2)" : "rgba(255,255,255,0.03)",
                color: activeDay === d ? "#fff" : "rgba(242,242,247,0.6)",
                fontSize: 11,
                fontWeight: 700,
                cursor: "pointer"
              }}
            >
              Day {d}
            </button>
          ))}
        </div>
      </div>

      {/* Daily Dose Checkboxes */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10, marginBottom: 14 }}>
        {[
          { key: "morning", label: "Morning (8:00 AM)", icon: "🌅" },
          { key: "afternoon", label: "Afternoon (1:00 PM)", icon: "☀️" },
          { key: "night", label: "Night (9:00 PM)", icon: "🌙" }
        ].map(({ key, label, icon }) => {
          const taken = dosesTaken[key];
          return (
            <div
              key={key}
              onClick={() => toggleDose(key)}
              style={{
                padding: "10px 12px",
                borderRadius: 10,
                border: `1px solid ${taken ? "rgba(48,209,88,0.35)" : "rgba(255,255,255,0.08)"}`,
                background: taken ? "rgba(48,209,88,0.08)" : "rgba(255,255,255,0.02)",
                cursor: "pointer",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                transition: "all 0.18s"
              }}
            >
              <div>
                <div style={{ fontSize: 11, color: "rgba(242,242,247,0.5)" }}>{icon} {label}</div>
                <div style={{ fontSize: 12.5, fontWeight: 700, color: taken ? "#30d158" : "#f2f2f7" }}>
                  {drugName} ({dosage})
                </div>
              </div>
              <div
                style={{
                  width: 20,
                  height: 20,
                  borderRadius: "50%",
                  border: `2px solid ${taken ? "#30d158" : "rgba(255,255,255,0.3)"}`,
                  background: taken ? "#30d158" : "transparent",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 10,
                  fontWeight: 800,
                  color: "#000"
                }}
              >
                {taken ? "✓" : ""}
              </div>
            </div>
          );
        })}
      </div>

      {/* Recovery Progression Slider */}
      <div style={{ background: "rgba(0,0,0,0.25)", padding: "10px 14px", borderRadius: 12, border: "1px solid rgba(255,255,255,0.06)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, marginBottom: 6 }}>
          <span style={{ color: "rgba(242,242,247,0.6)" }}>Self-Reported Symptom Improvement:</span>
          <span style={{ fontWeight: 800, color: recoveryRating >= 70 ? "#30d158" : recoveryRating >= 40 ? "#ffd60a" : "#ff453a" }}>
            {recoveryRating}% Recovered
          </span>
        </div>
        <input
          type="range"
          min="0"
          max="100"
          value={recoveryRating}
          onChange={(e) => setRecoveryRating(Number(e.target.value))}
          style={{ width: "100%", accentColor: recoveryRating >= 70 ? "#30d158" : recoveryRating >= 40 ? "#ffd60a" : "#ff453a" }}
        />
      </div>
    </div>
  );
}
