"use client";

import React, { useState } from "react";

const BODY_REGIONS = [
  {
    id: "head",
    labelEn: "Head, Cranium & Brain",
    labelTa: "தலை, மண்டை ஓடு & மூளை",
    labelHi: "सिर, कपाल और मस्तिष्क",
    latin: "Cranium / Encephalon",
    symptomText: "Severe throbbing unilateral headache with photophobia, forehead pressure, and nausea",
    muscle: "Frontalis & Temporalis",
    bone: "Frontal, Parietal & Temporal Bones",
    front: { cx: 100, cy: 36, r: 20 },
    back: { cx: 100, cy: 36, r: 20 },
    color: "#3b7eff"
  },
  {
    id: "throat_ent",
    labelEn: "Throat, Pharynx & Cervical Neck",
    labelTa: "தொண்டை, குரல்வளை & கழுத்து",
    labelHi: "गला, ग्रसनी और ग्रीवा गर्दन",
    latin: "Pharynx & Cervical Region",
    symptomText: "Painful sore throat with odynophagia (pain on swallowing), tonsillar redness, and cervical lymphadenopathy",
    muscle: "Sternocleidomastoid & Trapezius",
    bone: "C1–C7 Cervical Vertebrae & Hyoid Bone",
    front: { cx: 100, cy: 68, r: 14 },
    back: { cx: 100, cy: 68, r: 14 },
    color: "#5e5ce6"
  },
  {
    id: "chest",
    labelEn: "Thoracic Cage, Costochondral & Cardiopulmonary",
    labelTa: "மார்புக் கூடு, விலா எலும்பு & நுரையீரல்",
    labelHi: "वक्ष पिंजरा, पसली और फेफड़े",
    latin: "Thorax / Costochondral Junction",
    symptomText: "Sharp localized anterior chest wall tenderness on palpation over parasternal ribs, worsened by deep inspiration and torso twisting",
    muscle: "Pectoralis Major & Intercostals",
    bone: "Sternum, Costal Cartilage & True Ribs 1–7",
    front: { cx: 100, cy: 110, r: 24 },
    back: { cx: 100, cy: 110, r: 24 },
    color: "#ff453a"
  },
  {
    id: "upper_gi",
    labelEn: "Epigastrium & Upper Gastrointestinal",
    labelTa: "மேல் வயிறு & இரைப்பை",
    labelHi: "ऊपरी पेट और आमाशय",
    latin: "Epigastrium & Gastric Cavity",
    symptomText: "Burning epigastric pain, acid regurgitation, postprandial fullness, and mild nausea",
    muscle: "Upper Rectus Abdominis & Diaphragm",
    bone: "Xiphoid Process & Lower Costal Margin",
    front: { cx: 100, cy: 152, r: 18 },
    back: { cx: 100, cy: 152, r: 18 },
    color: "#ff9500"
  },
  {
    id: "lower_gi",
    labelEn: "Lower Abdomen, Iliocecal & Pelvis",
    labelTa: "அடிவயிறு, குடல் & இடுப்பு",
    labelHi: "निचला पेट और श्रोणि",
    latin: "Hypogastrium & Pelvic Cavity",
    symptomText: "Lower abdominal colicky cramping, watery loose stools, tenesmus, and intestinal spasms",
    muscle: "Lower Rectus & External Oblique",
    bone: "Iliac Crest, Pubis & Ischium",
    front: { cx: 100, cy: 192, r: 20 },
    back: { cx: 100, cy: 192, r: 20 },
    color: "#ffd60a"
  },
  {
    id: "left_arm",
    labelEn: "Left Deltoid, Biceps & Shoulder Girdle",
    labelTa: "இடது கை, தோள்பட்டை & தசை",
    labelHi: "बायां हाथ और कंधा",
    latin: "Brachium Sinistrum",
    symptomText: "Aching muscular shoulder pain with limited abduction and tenderness over the supraspinatus tendon",
    muscle: "Deltoid, Biceps Brachii & Rotator Cuff",
    bone: "Left Humerus, Clavicle & Acromion",
    front: { cx: 48, cy: 130, r: 16 },
    back: { cx: 152, cy: 130, r: 16 },
    color: "#30d158"
  },
  {
    id: "right_arm",
    labelEn: "Right Lateral Epicondyle & Forearm",
    labelTa: "வலது கை, முழங்கை & தசை",
    labelHi: "दायां हाथ और कोहनी",
    latin: "Brachium Dextrum & Epicondyle",
    symptomText: "Point tenderness over lateral epicondyle exacerbated by resisted wrist extension and gripping",
    muscle: "Extensor Carpi Radialis & Brachioradialis",
    bone: "Right Humerus, Radius & Ulna",
    front: { cx: 152, cy: 130, r: 16 },
    back: { cx: 48, cy: 130, r: 16 },
    color: "#30d158"
  },
  {
    id: "lower_spine",
    labelEn: "Lumbosacral Spine & Paraspinal Muscles",
    labelTa: "லும்பார் முதுகு & தண்டுவடம்",
    labelHi: "काठ का रीढ़ और पीठ",
    latin: "Columna Vertebralis Lumbalis (L1–L5)",
    symptomText: "Acute mechanical low back pain with paravertebral muscle spasm and stiffness on bending",
    muscle: "Erector Spinae & Quadratus Lumborum",
    bone: "L1–L5 Lumbar Vertebrae, Sacrum & Coccyx",
    front: { cx: 100, cy: 228, r: 18 },
    back: { cx: 100, cy: 168, r: 22 },
    color: "#bf5af2"
  },
  {
    id: "legs_joints",
    labelEn: "Knee Joint, Patella & Lower Extremity",
    labelTa: "முழங்கால் மூட்டு & கால்கள்",
    labelHi: "घुटना, जानुक और पैर",
    latin: "Articulatio Genus & Tibia",
    symptomText: "Periarticular knee pain, joint effusion, stiffness after resting, and localized crepitus",
    muscle: "Quadriceps Femoris & Gastrocnemius",
    bone: "Femur Condyles, Patella, Tibia & Fibula",
    front: { cx: 100, cy: 295, r: 24 },
    back: { cx: 100, cy: 295, r: 24 },
    color: "#64d2ff"
  },
  {
    id: "skin",
    labelEn: "Cutaneous Integumentary System",
    labelTa: "தோல் & மேல்தோல் தடிப்புகள்",
    labelHi: "त्वचा और बाह्यत्वचा",
    latin: "Systema Integumentare",
    symptomText: "Pruritic erythematous wheals and urticarial plaques with central edema and cutaneous flare",
    muscle: "Subcutaneous Dermis & Epidermis",
    bone: "Superficial Cutaneous Dermal Layer",
    front: { cx: 162, cy: 215, r: 15 },
    back: { cx: 38, cy: 215, r: 15 },
    color: "#ff375f"
  }
];

export default function BodyMap({ onSelectRegion, lang = "en" }) {
  const [selectedId, setSelectedId] = useState("chest");
  const [viewMode, setViewMode] = useState("anterior"); // 'anterior' | 'posterior'
  const [anatomicalLayer, setAnatomicalLayer] = useState("combined"); // 'muscles' | 'bones' | 'combined'

  const handleRegionClick = (region) => {
    setSelectedId(region.id);
    const label = lang === "ta" ? region.labelTa : lang === "hi" ? region.labelHi : region.labelEn;
    if (onSelectRegion) {
      onSelectRegion({
        regionId: region.id,
        regionName: label,
        symptomText: region.symptomText
      });
    }
  };

  const isBackView = viewMode === "posterior";
  const activeRegion = BODY_REGIONS.find((r) => r.id === selectedId) || BODY_REGIONS[2];

  return (
    <div
      className="glass"
      style={{
        padding: "22px 26px",
        borderRadius: 22,
        border: "1px solid rgba(59,126,255,0.3)",
        background: "linear-gradient(145deg, rgba(59,126,255,0.08) 0%, rgba(6,9,20,0.96) 100%)",
        boxShadow: "0 12px 40px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.1)",
        animation: "fadeUp 0.35s ease"
      }}
    >
      {/* 3D Anatomical Top Toolbar */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12, marginBottom: 18 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div style={{ width: 38, height: 38, borderRadius: 12, background: "linear-gradient(135deg, #3b7eff, #7c3aed)", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 0 18px rgba(59,126,255,0.45)" }}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>
              <polyline points="3.27 6.96 12 12.01 20.73 6.96"/>
              <line x1="12" y1="22.08" x2="12" y2="12"/>
            </svg>
          </div>
          <div>
            <div style={{ fontSize: 13.5, fontWeight: 800, color: "#93c5fd", letterSpacing: "0.04em", textTransform: "uppercase", display: "flex", alignItems: "center", gap: 7 }}>
              <span>3D VOLUMETRIC HUMAN ANATOMY</span>
              <span style={{ fontSize: 10, padding: "2px 7px", borderRadius: 6, background: "rgba(48,209,88,0.15)", color: "#30d158", border: "1px solid rgba(48,209,88,0.3)" }}>
                REALISTIC 3D
              </span>
            </div>
            <div style={{ fontSize: 11, color: "rgba(242,242,247,0.5)" }}>
              {lang === "ta" ? "தசை & எலும்பு மண்டலத்தை தேர்வு செய்து பகுப்பாய்வு செய்யவும்" : lang === "hi" ? "मांसपेशियों और कंकाल प्रणाली की जांच करें" : "Interactive 3D Musculoskeletal & Skeletal Anatomical Model"}
            </div>
          </div>
        </div>

        {/* View Orientation & Anatomical Layer Controls */}
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          {/* Front / Back Toggle */}
          <div style={{ display: "flex", gap: 4, background: "rgba(0,0,0,0.5)", padding: 3, borderRadius: 10, border: "1px solid rgba(255,255,255,0.08)" }}>
            <button
              type="button"
              onClick={() => setViewMode("anterior")}
              style={{
                padding: "6px 12px",
                borderRadius: 8,
                border: "none",
                background: viewMode === "anterior" ? "linear-gradient(135deg, #3b7eff, #2563eb)" : "transparent",
                color: viewMode === "anterior" ? "#fff" : "rgba(242,242,247,0.6)",
                fontSize: 11,
                fontWeight: 700,
                cursor: "pointer",
                boxShadow: viewMode === "anterior" ? "0 2px 8px rgba(59,126,255,0.4)" : "none",
                transition: "all 0.2s"
              }}
            >
              3D Anterior (Front)
            </button>
            <button
              type="button"
              onClick={() => setViewMode("posterior")}
              style={{
                padding: "6px 12px",
                borderRadius: 8,
                border: "none",
                background: viewMode === "posterior" ? "linear-gradient(135deg, #3b7eff, #2563eb)" : "transparent",
                color: viewMode === "posterior" ? "#fff" : "rgba(242,242,247,0.6)",
                fontSize: 11,
                fontWeight: 700,
                cursor: "pointer",
                boxShadow: viewMode === "posterior" ? "0 2px 8px rgba(59,126,255,0.4)" : "none",
                transition: "all 0.2s"
              }}
            >
              3D Posterior (Back)
            </button>
          </div>

          {/* Anatomical Layer Selector */}
          <div style={{ display: "flex", gap: 4, background: "rgba(0,0,0,0.5)", padding: 3, borderRadius: 10, border: "1px solid rgba(255,255,255,0.08)" }}>
            {[
              { id: "combined", label: "⚡ X-Ray" },
              { id: "muscles", label: "🧬 Muscles" },
              { id: "bones", label: "🦴 Bones" },
            ].map((layer) => (
              <button
                key={layer.id}
                type="button"
                onClick={() => setAnatomicalLayer(layer.id)}
                style={{
                  padding: "6px 10px",
                  borderRadius: 8,
                  border: "none",
                  background: anatomicalLayer === layer.id ? "rgba(59,126,255,0.3)" : "transparent",
                  color: anatomicalLayer === layer.id ? "#fff" : "rgba(242,242,247,0.6)",
                  fontSize: 11,
                  fontWeight: 700,
                  cursor: "pointer",
                  borderWidth: 1,
                  borderStyle: "solid",
                  borderColor: anatomicalLayer === layer.id ? "#3b7eff" : "transparent",
                  transition: "all 0.2s"
                }}
              >
                {layer.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main 3D Canvas + Region Explorer */}
      <div style={{ display: "grid", gridTemplateColumns: "200px 1fr", gap: 20, alignItems: "center" }}>
        
        {/* 3D Viewport */}
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", position: "relative" }}>
          
          {/* Depth Backlight Glow */}
          <div
            style={{
              position: "absolute",
              top: 20,
              width: 160,
              height: 240,
              borderRadius: "50%",
              background: anatomicalLayer === "bones" 
                ? "radial-gradient(circle, rgba(167,139,250,0.25) 0%, transparent 70%)" 
                : "radial-gradient(circle, rgba(59,126,255,0.25) 0%, transparent 70%)",
              filter: "blur(24px)",
              pointerEvents: "none"
            }}
          />

          <svg
            viewBox="0 0 200 370"
            style={{
              width: 180,
              height: 280,
              filter: "drop-shadow(0 10px 28px rgba(0,0,0,0.7))",
              overflow: "visible"
            }}
          >
            <defs>
              {/* 3D Realistic Muscle Shading */}
              <radialGradient id="muscleHead" cx="40%" cy="35%" r="65%">
                <stop offset="0%" stopColor="#ff7a70" />
                <stop offset="45%" stopColor="#d9383a" />
                <stop offset="85%" stopColor="#8f1d24" />
                <stop offset="100%" stopColor="#4a0f12" />
              </radialGradient>

              <linearGradient id="muscleTorso" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#ff8577" />
                <stop offset="40%" stopColor="#e11d48" />
                <stop offset="80%" stopColor="#9f1239" />
                <stop offset="100%" stopColor="#4c0519" />
              </linearGradient>

              <linearGradient id="muscleLimbs" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#fb7185" />
                <stop offset="50%" stopColor="#be123c" />
                <stop offset="100%" stopColor="#4c0519" />
              </linearGradient>

              {/* 3D Realistic Bone Shading */}
              <radialGradient id="boneHead" cx="40%" cy="35%" r="65%">
                <stop offset="0%" stopColor="#ffffff" />
                <stop offset="50%" stopColor="#e2e8f0" />
                <stop offset="85%" stopColor="#94a3b8" />
                <stop offset="100%" stopColor="#475569" />
              </radialGradient>

              <linearGradient id="boneShade" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#f8fafc" />
                <stop offset="45%" stopColor="#cbd5e1" />
                <stop offset="85%" stopColor="#64748b" />
                <stop offset="100%" stopColor="#334155" />
              </linearGradient>

              <linearGradient id="hologramSpine" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#38bdf8" />
                <stop offset="50%" stopColor="#3b7eff" />
                <stop offset="100%" stopColor="#6366f1" />
              </linearGradient>

              <filter id="boneGlow" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="3.5" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
            </defs>

            {/* 1. SKELETAL BONE LAYER */}
            {(anatomicalLayer === "bones" || anatomicalLayer === "combined") && (
              <g className="skeletal-bones" opacity={anatomicalLayer === "combined" ? 0.85 : 1}>
                {/* Cranium Skull */}
                <ellipse cx="100" cy="36" rx="16" ry="20" fill="url(#boneHead)" stroke="#e2e8f0" strokeWidth="1" />
                {!isBackView && (
                  <>
                    <ellipse cx="94" cy="34" rx="3.5" ry="3.5" fill="#0f172a" opacity="0.75" />
                    <ellipse cx="106" cy="34" rx="3.5" ry="3.5" fill="#0f172a" opacity="0.75" />
                    <polygon points="100,38 98,44 102,44" fill="#0f172a" opacity="0.6" />
                    <line x1="93" y1="49" x2="107" y2="49" stroke="#0f172a" strokeWidth="1.2" />
                  </>
                )}

                {/* Cervical & Thoracic Spine Column */}
                <path d="M100,56 L100,215" stroke="url(#hologramSpine)" strokeWidth="4" strokeLinecap="round" filter="url(#boneGlow)" />
                {[60, 70, 80, 92, 104, 116, 128, 140, 152, 164, 176, 188, 200, 212].map((y) => (
                  <circle key={y} cx="100" cy={y} r="2.4" fill="#f8fafc" stroke="#3b7eff" strokeWidth="0.8" />
                ))}

                {/* Clavicles */}
                <path d="M72,74 Q100,80 128,74" fill="none" stroke="url(#boneShade)" strokeWidth="3" strokeLinecap="round" />

                {/* Sternum / Breastbone (Front View) */}
                {!isBackView && (
                  <polygon points="98,82 102,82 101,135 99,135" fill="#ffffff" stroke="#cbd5e1" strokeWidth="1" />
                )}

                {/* Ribcage / Costal Cartilages */}
                {[90, 102, 114, 126, 138, 150].map((y, idx) => (
                  <g key={idx}>
                    <path d={`M98,${y} Q${68 - idx * 2},${y - 4} ${65 - idx * 2},${y + 12}`} fill="none" stroke="#e2e8f0" strokeWidth="2.2" opacity="0.9" />
                    <path d={`M102,${y} Q${132 + idx * 2},${y - 4} ${135 + idx * 2},${y + 12}`} fill="none" stroke="#e2e8f0" strokeWidth="2.2" opacity="0.9" />
                  </g>
                ))}

                {/* Pelvic Girdle & Iliac Crest */}
                <path d="M74,195 Q100,185 126,195 Q120,230 100,226 Q80,230 74,195 Z" fill="url(#boneShade)" stroke="#f8fafc" strokeWidth="1" />

                {/* Arm Bones (Humerus, Radius, Ulna) */}
                <line x1="68" y1="80" x2="48" y2="135" stroke="url(#boneShade)" strokeWidth="4.5" strokeLinecap="round" />
                <line x1="48" y1="135" x2="38" y2="195" stroke="url(#boneShade)" strokeWidth="3.5" strokeLinecap="round" />

                <line x1="132" y1="80" x2="152" y2="135" stroke="url(#boneShade)" strokeWidth="4.5" strokeLinecap="round" />
                <line x1="152" y1="135" x2="162" y2="195" stroke="url(#boneShade)" strokeWidth="3.5" strokeLinecap="round" />

                {/* Leg Bones (Femur, Patella, Tibia, Fibula) */}
                <line x1="82" y1="225" x2="80" y2="285" stroke="url(#boneShade)" strokeWidth="5.5" strokeLinecap="round" />
                <circle cx="80" cy="285" r="4.5" fill="#ffffff" stroke="#94a3b8" strokeWidth="1" />
                <line x1="80" y1="285" x2="78" y2="355" stroke="url(#boneShade)" strokeWidth="4.5" strokeLinecap="round" />

                <line x1="118" y1="225" x2="120" y2="285" stroke="url(#boneShade)" strokeWidth="5.5" strokeLinecap="round" />
                <circle cx="120" cy="285" r="4.5" fill="#ffffff" stroke="#94a3b8" strokeWidth="1" />
                <line x1="120" y1="285" x2="122" y2="355" stroke="url(#boneShade)" strokeWidth="4.5" strokeLinecap="round" />
              </g>
            )}

            {/* 2. MUSCULAR ANATOMY LAYER */}
            {(anatomicalLayer === "muscles" || anatomicalLayer === "combined") && (
              <g className="muscular-system" opacity={anatomicalLayer === "combined" ? 0.45 : 0.95}>
                {/* Head / Cranial Muscle Form */}
                <ellipse cx="100" cy="36" rx="19" ry="24" fill="url(#muscleHead)" stroke="#fb7185" strokeWidth="1" />

                {/* Deltoids & Shoulders */}
                <path d="M68,75 Q52,95 56,120 Q66,115 72,85 Z" fill="url(#muscleLimbs)" />
                <path d="M132,75 Q148,95 144,120 Q134,115 128,85 Z" fill="url(#muscleLimbs)" />

                {/* Pectoralis Major Chest Muscle Contours */}
                {!isBackView ? (
                  <>
                    <path d="M72,82 Q100,88 100,118 Q76,124 68,102 Z" fill="url(#muscleTorso)" stroke="#fb7185" strokeWidth="0.8" />
                    <path d="M128,82 Q100,88 100,118 Q124,124 132,102 Z" fill="url(#muscleTorso)" stroke="#fb7185" strokeWidth="0.8" />
                    {/* Rectus Abdominis 6-Pack Core */}
                    <rect x="88" y="132" width="10" height="12" rx="2" fill="url(#muscleTorso)" opacity="0.8" />
                    <rect x="102" y="132" width="10" height="12" rx="2" fill="url(#muscleTorso)" opacity="0.8" />
                    <rect x="88" y="148" width="10" height="12" rx="2" fill="url(#muscleTorso)" opacity="0.8" />
                    <rect x="102" y="148" width="10" height="12" rx="2" fill="url(#muscleTorso)" opacity="0.8" />
                    <rect x="88" y="164" width="10" height="14" rx="2" fill="url(#muscleTorso)" opacity="0.8" />
                    <rect x="102" y="164" width="10" height="14" rx="2" fill="url(#muscleTorso)" opacity="0.8" />
                  </>
                ) : (
                  <>
                    {/* Trapezius & Latissimus Dorsi (Back) */}
                    <polygon points="100,68 68,85 100,140 132,85" fill="url(#muscleTorso)" opacity="0.85" />
                    <path d="M68,105 Q100,135 68,175 Q62,140 68,105 Z" fill="url(#muscleTorso)" />
                    <path d="M132,105 Q100,135 132,175 Q138,140 132,105 Z" fill="url(#muscleTorso)" />
                    {/* Gluteus Maximus */}
                    <ellipse cx="88" cy="216" rx="14" ry="12" fill="url(#muscleTorso)" />
                    <ellipse cx="112" cy="216" rx="14" ry="12" fill="url(#muscleTorso)" />
                  </>
                )}

                {/* Biceps & Forearms */}
                <path d="M52,118 Q40,145 42,185 Q48,185 54,155 Q56,128 52,118 Z" fill="url(#muscleLimbs)" />
                <path d="M148,118 Q160,145 158,185 Q152,185 146,155 Q144,128 148,118 Z" fill="url(#muscleLimbs)" />

                {/* Quadriceps / Hamstrings */}
                <path d="M74,220 Q66,265 72,285 Q84,285 88,255 Q92,230 86,220 Z" fill="url(#muscleLimbs)" />
                <path d="M126,220 Q134,265 128,285 Q116,285 112,255 Q108,230 114,220 Z" fill="url(#muscleLimbs)" />

                {/* Gastrocnemius Calves */}
                <path d="M72,295 Q68,325 74,355 Q82,355 84,325 Q82,295 72,295 Z" fill="url(#muscleLimbs)" />
                <path d="M128,295 Q132,325 126,355 Q118,355 116,325 Q118,295 128,295 Z" fill="url(#muscleLimbs)" />
              </g>
            )}

            {/* 3. INTERACTIVE 3D HOLOGRAPHIC DIAGNOSTIC BEACONS */}
            {BODY_REGIONS.map((r) => {
              const coords = isBackView ? r.back : r.front;
              const isSelected = selectedId === r.id;
              return (
                <g
                  key={r.id}
                  onClick={() => handleRegionClick(r)}
                  style={{ cursor: "pointer", transition: "all 0.25s" }}
                >
                  {/* Outer Radar Target */}
                  <circle
                    cx={coords.cx}
                    cy={coords.cy}
                    r={coords.r}
                    fill={isSelected ? r.color : "rgba(59,126,255,0.12)"}
                    fillOpacity={isSelected ? 0.5 : 0.15}
                    stroke={isSelected ? r.color : "rgba(255,255,255,0.4)"}
                    strokeWidth={isSelected ? 2.5 : 1}
                    filter={isSelected ? "url(#boneGlow)" : "none"}
                  />

                  {/* Orbit Ring on Selection */}
                  {isSelected && (
                    <circle
                      cx={coords.cx}
                      cy={coords.cy}
                      r={coords.r + 6}
                      fill="none"
                      stroke={r.color}
                      strokeWidth="2"
                      strokeDasharray="4,3"
                      style={{ animation: "spin 4s linear infinite" }}
                    />
                  )}

                  {/* Core Light Center Point */}
                  <circle
                    cx={coords.cx}
                    cy={coords.cy}
                    r="4.5"
                    fill={isSelected ? "#ffffff" : r.color}
                    filter="drop-shadow(0 0 8px #ffffff)"
                  />
                </g>
              );
            })}
          </svg>
        </div>

        {/* Anatomical Regions Explorer & Clinical Focus */}
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            {BODY_REGIONS.map((r) => {
              const isSelected = selectedId === r.id;
              const label = lang === "ta" ? r.labelTa : lang === "hi" ? r.labelHi : r.labelEn;
              return (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => handleRegionClick(r)}
                  style={{
                    padding: "9px 12px",
                    borderRadius: 11,
                    border: `1px solid ${isSelected ? r.color : "rgba(255,255,255,0.08)"}`,
                    background: isSelected ? "linear-gradient(135deg, rgba(59,126,255,0.25) 0%, rgba(37,99,235,0.35) 100%)" : "rgba(255,255,255,0.03)",
                    color: isSelected ? "#fff" : "rgba(242,242,247,0.75)",
                    fontSize: 12,
                    fontWeight: isSelected ? 800 : 500,
                    cursor: "pointer",
                    textAlign: "left",
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    transition: "all 0.2s",
                    boxShadow: isSelected ? `0 4px 16px ${r.color}40` : "none",
                    display: "flex",
                    alignItems: "center",
                    gap: 8
                  }}
                >
                  <span style={{ width: 8, height: 8, borderRadius: "50%", background: r.color, flexShrink: 0, boxShadow: isSelected ? `0 0 10px ${r.color}` : "none" }} />
                  <span style={{ overflow: "hidden", textOverflow: "ellipsis" }}>{label}</span>
                </button>
              );
            })}
          </div>

          {/* Active 3D Anatomical & Skeletal Structure Focus Card */}
          <div style={{ background: "rgba(0,0,0,0.4)", padding: "14px 16px", borderRadius: 14, border: "1px solid rgba(59,126,255,0.25)", display: "flex", flexDirection: "column", gap: 6, marginTop: 4 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontSize: 16 }}>🎯</span>
                <span style={{ fontSize: 13.5, fontWeight: 800, color: "#fff" }}>
                  {lang === "ta" ? activeRegion.labelTa : lang === "hi" ? activeRegion.labelHi : activeRegion.labelEn}
                </span>
              </div>
              <span style={{ fontSize: 11, fontWeight: 700, color: "#93c5fd", background: "rgba(59,126,255,0.18)", padding: "2px 9px", borderRadius: 8, border: "1px solid rgba(59,126,255,0.3)" }}>
                {activeRegion.latin}
              </span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginTop: 4, fontSize: 11 }}>
              <div style={{ background: "rgba(255,255,255,0.03)", padding: "6px 10px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.06)" }}>
                <span style={{ color: "#fb7185", fontWeight: 700 }}>🧬 Muscles: </span>
                <span style={{ color: "rgba(242,242,247,0.75)" }}>{activeRegion.muscle}</span>
              </div>
              <div style={{ background: "rgba(255,255,255,0.03)", padding: "6px 10px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.06)" }}>
                <span style={{ color: "#c084fc", fontWeight: 700 }}>🦴 Bones: </span>
                <span style={{ color: "rgba(242,242,247,0.75)" }}>{activeRegion.bone}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
