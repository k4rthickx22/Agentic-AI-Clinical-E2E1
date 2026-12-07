"use client";

import React from "react";

// Curated library of verified local image assets in frontend/public/images/conditions/
export const LOCAL_CONDITION_ASSETS = [
  { id: "headache", src: "/images/conditions/headache/headache.jpg", title: "Temple Massage", subtitle: "Gentle circular acupressure on temples eases tension and cranial pressure.", tag: "Relief" },
  { id: "sinus", src: "/images/conditions/headache/sinus.jpg", title: "Steam Inhalation", subtitle: "Warm moist steam opens nasal passages and relieves congestion.", tag: "Therapy" },
  { id: "cold", src: "/images/conditions/cold/cold.jpg", title: "Rest & Recovery", subtitle: "Adequate restful sleep restores immune vitality and speeds healing.", tag: "Self-Care" },
  { id: "throat", src: "/images/conditions/throat/sore_throat.jpg", title: "Warm Herbal Fluids", subtitle: "Warm ginger, tulsi, and honey tea soothes inflamed mucosal lining.", tag: "Remedy" },
  { id: "muscle", src: "/images/conditions/muscle/muscle_strain.jpg", title: "Targeted Ice / Heat", subtitle: "Cold pack reduces acute swelling, followed by warm compress.", tag: "Therapy" },
  { id: "back", src: "/images/conditions/back/back_strain.jpg", title: "Spine Decompression", subtitle: "Lumbar support and gentle stretching relieve spinal strain.", tag: "Mobility" },
  { id: "ankle", src: "/images/conditions/ankle/ankle_sprain.jpg", title: "Elevation & RICE", subtitle: "Elevate affected limb above heart level to drain fluid buildup.", tag: "Recovery" },
  { id: "reflux", src: "/images/conditions/digestive/acid_reflux.jpg", title: "Upright Posture", subtitle: "Keep upper body elevated after meals to prevent acid backflow.", tag: "Digestion" },
  { id: "diarrhea", src: "/images/conditions/digestive/diarrhea.jpg", title: "Electrolyte Hydration", subtitle: "Sip oral rehydration solution regularly to balance vital salts.", tag: "Hydration" },
  { id: "constipation", src: "/images/conditions/digestive/constipation.jpg", title: "High-Fiber Diet", subtitle: "Hydration combined with dietary fiber promotes smooth motility.", tag: "Nutrition" },
  { id: "skin", src: "/images/conditions/skin/dermatitis.jpg", title: "Cool Compress & Aloe", subtitle: "Soothes irritated epidermal layers and calms itching sensations.", tag: "Skin Relief" },
  { id: "allergy", src: "/images/conditions/allergy/rhinitis.jpg", title: "Allergen Rinse", subtitle: "Gentle saline rinse clears airborne allergens and particles.", tag: "Allergy Care" }
];

export function getHorizontalGallery(conditionName = "", symptoms = "") {
  const condLower = String(conditionName || "").toLowerCase();
  const symLower = String(symptoms || "").toLowerCase();
  const combined = `${condLower} ${symLower}`;

  const scored = LOCAL_CONDITION_ASSETS.map((asset) => {
    let score = 0;
    if (combined.includes(asset.id)) score += 10;
    if (asset.id === "headache" && (combined.includes("head") || combined.includes("migraine") || combined.includes("tension"))) score += 8;
    if (asset.id === "cold" && (combined.includes("cold") || combined.includes("cough") || combined.includes("fever") || combined.includes("flu"))) score += 8;
    if (asset.id === "throat" && (combined.includes("throat") || combined.includes("swallow") || combined.includes("pharyng"))) score += 8;
    if (asset.id === "sinus" && (combined.includes("sinus") || combined.includes("nose") || combined.includes("mucus") || combined.includes("congest"))) score += 8;
    if (asset.id === "muscle" && (combined.includes("muscle") || combined.includes("strain") || combined.includes("sore") || combined.includes("body pain") || combined.includes("workout"))) score += 8;
    if (asset.id === "back" && (combined.includes("back") || combined.includes("lumbar") || combined.includes("spine"))) score += 8;
    if (asset.id === "ankle" && (combined.includes("ankle") || combined.includes("sprain") || combined.includes("twist") || combined.includes("foot"))) score += 8;
    if (asset.id === "reflux" && (combined.includes("reflux") || combined.includes("heartburn") || combined.includes("acid") || combined.includes("gerd"))) score += 8;
    if (asset.id === "diarrhea" && (combined.includes("diarrhea") || combined.includes("loose") || combined.includes("stomach flu") || combined.includes("gastro"))) score += 8;
    if (asset.id === "constipation" && (combined.includes("constipat") || combined.includes("hard stool") || combined.includes("bowel"))) score += 8;
    if (asset.id === "skin" && (combined.includes("skin") || combined.includes("rash") || combined.includes("derma") || combined.includes("itch"))) score += 8;
    if (asset.id === "allergy" && (combined.includes("allerg") || combined.includes("rhinitis") || combined.includes("sneeze") || combined.includes("pollen"))) score += 8;
    return { ...asset, score };
  });

  scored.sort((a, b) => b.score - a.score);
  return scored.slice(0, 4);
}

/**
 * HorizontalRecoveryGallery
 * Renders home-care illustrations in a horizontal scroll row at the bottom of diagnosis results.
 */
export function HorizontalRecoveryGallery({ conditionName, symptoms }) {
  const items = getHorizontalGallery(conditionName, symptoms);

  return (
    <div
      className="glass"
      style={{
        padding: 18,
        border: "1px solid rgba(59,126,255,0.22)",
        background: "linear-gradient(135deg, rgba(59,126,255,0.05) 0%, rgba(48,209,88,0.03) 100%)"
      }}
    >
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
          <span style={{ fontSize: 20 }}>🖼️</span>
          <div>
            <div style={{ fontSize: 11.5, fontWeight: 700, color: "#3b7eff", letterSpacing: "0.05em" }}>
              HOME-CARE VISUAL RECOVERY GUIDE
            </div>
            <div style={{ fontSize: 10.5, color: "rgba(242,242,247,0.55)" }}>
              Visual self-care & symptomatic relief techniques
            </div>
          </div>
        </div>
        <span style={{ fontSize: 10.5, color: "rgba(59,126,255,0.8)", fontWeight: 600 }}>
          Swipe Horizontally ➔
        </span>
      </div>

      {/* Horizontal Scroll Row */}
      <div
        style={{
          display: "flex",
          gap: 12,
          overflowX: "auto",
          paddingBottom: 6,
          WebkitOverflowScrolling: "touch",
          scrollbarWidth: "thin"
        }}
      >
        {items.map((item, idx) => (
          <div
            key={idx}
            style={{
              minWidth: 200,
              maxWidth: 220,
              flex: "0 0 auto",
              borderRadius: 12,
              overflow: "hidden",
              background: "rgba(255,255,255,0.03)",
              border: "1px solid rgba(255,255,255,0.08)",
              display: "flex",
              flexDirection: "column",
              transition: "transform 0.2s ease, border-color 0.2s ease"
            }}
          >
            <div style={{ width: "100%", height: 115, position: "relative", overflow: "hidden", background: "rgba(0,0,0,0.3)" }}>
              <img
                src={item.src}
                alt={item.title}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  display: "block"
                }}
                loading="lazy"
                onError={(e) => {
                  e.target.style.display = "none";
                }}
              />
              <span
                style={{
                  position: "absolute",
                  top: 7,
                  right: 7,
                  fontSize: 9.5,
                  fontWeight: 700,
                  padding: "2px 7px",
                  borderRadius: 8,
                  background: "rgba(0,0,0,0.65)",
                  backdropFilter: "blur(4px)",
                  color: "#fff",
                  border: "1px solid rgba(255,255,255,0.15)"
                }}
              >
                {item.tag}
              </span>
            </div>
            <div style={{ padding: "10px 12px", flex: 1, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
              <div>
                <div style={{ fontSize: 12.5, fontWeight: 700, color: "#f2f2f7", marginBottom: 3 }}>
                  {item.title}
                </div>
                <div style={{ fontSize: 11, color: "rgba(242,242,247,0.65)", lineHeight: 1.4 }}>
                  {item.subtitle}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
