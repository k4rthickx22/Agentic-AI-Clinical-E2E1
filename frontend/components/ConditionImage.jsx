"use client";

// Maps condition canonical names / display names to local image paths + alt text
// All images served from /images/conditions/ inside frontend/public/
const CONDITION_IMAGE_MAP = {
  // Headache family
  "Tension-Type Headache": {
    src: "/images/conditions/headache/headache.jpg",
    alt: "Person gently massaging temples for tension headache relief",
    color: "#3b7eff",
  },
  "Tension Headache": {
    src: "/images/conditions/headache/headache.jpg",
    alt: "Person gently massaging temples for tension headache relief",
    color: "#3b7eff",
  },
  "Acute Rhinosinusitis & Sinus Pressure": {
    src: "/images/conditions/headache/sinus.jpg",
    alt: "Sinus cavities highlighted with steam inhalation for relief",
    color: "#5e9eff",
  },
  "Sinus Headache": {
    src: "/images/conditions/headache/sinus.jpg",
    alt: "Sinus cavities highlighted with steam inhalation for relief",
    color: "#5e9eff",
  },
  // Respiratory / Cold
  "Common Cold (Viral Upper Respiratory Infection)": {
    src: "/images/conditions/cold/cold.jpg",
    alt: "Person resting comfortably at home with warm tea and tissues",
    color: "#4ade80",
  },
  "Common Cold": {
    src: "/images/conditions/cold/cold.jpg",
    alt: "Person resting comfortably at home with warm tea and tissues",
    color: "#4ade80",
  },
  // Musculoskeletal
  "Acute Musculoskeletal Strain": {
    src: "/images/conditions/muscle/muscle_strain.jpg",
    alt: "Human figure with highlighted muscle soreness and ice pack for recovery",
    color: "#fb923c",
  },
  "Muscle Strain": {
    src: "/images/conditions/muscle/muscle_strain.jpg",
    alt: "Human figure with highlighted muscle soreness and ice pack for recovery",
    color: "#fb923c",
  },
  "Acute Mechanical Low Back Strain": {
    src: "/images/conditions/back/back_strain.jpg",
    alt: "Person with lower back pain showing lumbar region with heat pad",
    color: "#f97316",
  },
  "Lower Back Pain": {
    src: "/images/conditions/back/back_strain.jpg",
    alt: "Person with lower back pain showing lumbar region with heat pad",
    color: "#f97316",
  },
  "Chest Wall Musculoskeletal Strain (Costochondritis)": {
    src: "/images/conditions/chest/costochondritis.jpg",
    alt: "Transparent torso showing rib cartilage junctions highlighted for costochondritis",
    color: "#a78bfa",
  },
  "Costochondritis": {
    src: "/images/conditions/chest/costochondritis.jpg",
    alt: "Transparent torso showing rib cartilage junctions highlighted for costochondritis",
    color: "#a78bfa",
  },
  "Minor Inversion Ankle Sprain": {
    src: "/images/conditions/ankle/ankle_sprain.jpg",
    alt: "Ankle sprain with RICE method - ice pack and elevation on pillow",
    color: "#34d399",
  },
  "Ankle Sprain": {
    src: "/images/conditions/ankle/ankle_sprain.jpg",
    alt: "Ankle sprain with RICE method - ice pack and elevation on pillow",
    color: "#34d399",
  },
  // Digestive
  "Mild Gastroesophageal Reflux / Dyspepsia": {
    src: "/images/conditions/digestive/acid_reflux.jpg",
    alt: "Digestive system illustration showing acid reflux and helpful foods",
    color: "#fb7185",
  },
  "Acid Reflux": {
    src: "/images/conditions/digestive/acid_reflux.jpg",
    alt: "Digestive system illustration showing acid reflux and helpful foods",
    color: "#fb7185",
  },
  "Mild Acute Gastroenteritis / Non-Invasive Diarrhea": {
    src: "/images/conditions/digestive/diarrhea.jpg",
    alt: "Person resting comfortably with oral rehydration solution for digestive recovery",
    color: "#2dd4bf",
  },
  "Diarrhea": {
    src: "/images/conditions/digestive/diarrhea.jpg",
    alt: "Person resting comfortably with oral rehydration solution for digestive recovery",
    color: "#2dd4bf",
  },
  "Acute Uncomplicated Constipation": {
    src: "/images/conditions/digestive/constipation.jpg",
    alt: "High fiber foods and water for digestive health and constipation relief",
    color: "#86efac",
  },
  "Constipation": {
    src: "/images/conditions/digestive/constipation.jpg",
    alt: "High fiber foods and water for digestive health and constipation relief",
    color: "#86efac",
  },
  // Skin
  "Localized Contact Dermatitis / Skin Allergy": {
    src: "/images/conditions/skin/dermatitis.jpg",
    alt: "Arm with mild contact dermatitis rash with soothing cream and aloe vera",
    color: "#f472b6",
  },
  "Skin Allergy": {
    src: "/images/conditions/skin/dermatitis.jpg",
    alt: "Arm with mild contact dermatitis rash with soothing cream and aloe vera",
    color: "#f472b6",
  },
  // ENT / Allergy
  "Acute Viral Pharyngitis / Sore Throat": {
    src: "/images/conditions/throat/sore_throat.jpg",
    alt: "Person soothing sore throat with warm tea with honey and lemon",
    color: "#fbbf24",
  },
  "Sore Throat": {
    src: "/images/conditions/throat/sore_throat.jpg",
    alt: "Person soothing sore throat with warm tea with honey and lemon",
    color: "#fbbf24",
  },
  "Mild Allergic Rhinitis / Seasonal Allergies": {
    src: "/images/conditions/allergy/rhinitis.jpg",
    alt: "Person sneezing outdoors with nasal spray and tissues for seasonal allergy relief",
    color: "#4ade80",
  },
  "Allergic Rhinitis": {
    src: "/images/conditions/allergy/rhinitis.jpg",
    alt: "Person sneezing outdoors with nasal spray and tissues for seasonal allergy relief",
    color: "#4ade80",
  },
};

// Fuzzy lookup — match by substring of the condition name
function lookupCondition(conditionName) {
  if (!conditionName) return null;
  const lower = conditionName.toLowerCase();

  // Direct key match first
  for (const [key, val] of Object.entries(CONDITION_IMAGE_MAP)) {
    if (key.toLowerCase() === lower) return val;
  }

  // Substring match
  for (const [key, val] of Object.entries(CONDITION_IMAGE_MAP)) {
    if (lower.includes(key.toLowerCase()) || key.toLowerCase().includes(lower)) return val;
  }

  // Keyword-based fallback
  if (lower.includes("headache") || lower.includes("migraine")) return CONDITION_IMAGE_MAP["Tension-Type Headache"];
  if (lower.includes("cold") || lower.includes("cough") || lower.includes("runny")) return CONDITION_IMAGE_MAP["Common Cold (Viral Upper Respiratory Infection)"];
  if (lower.includes("muscle") || lower.includes("strain") || lower.includes("body ache")) return CONDITION_IMAGE_MAP["Acute Musculoskeletal Strain"];
  if (lower.includes("back") || lower.includes("lumbar")) return CONDITION_IMAGE_MAP["Acute Mechanical Low Back Strain"];
  if (lower.includes("throat") || lower.includes("pharyngitis")) return CONDITION_IMAGE_MAP["Acute Viral Pharyngitis / Sore Throat"];
  if (lower.includes("reflux") || lower.includes("heartburn") || lower.includes("acid")) return CONDITION_IMAGE_MAP["Mild Gastroesophageal Reflux / Dyspepsia"];
  if (lower.includes("diarrhea") || lower.includes("gastroenteritis")) return CONDITION_IMAGE_MAP["Mild Acute Gastroenteritis / Non-Invasive Diarrhea"];
  if (lower.includes("constipation")) return CONDITION_IMAGE_MAP["Acute Uncomplicated Constipation"];
  if (lower.includes("rash") || lower.includes("skin") || lower.includes("dermatitis") || lower.includes("allergy")) {
    if (lower.includes("rhinitis") || lower.includes("sneez") || lower.includes("pollen")) return CONDITION_IMAGE_MAP["Mild Allergic Rhinitis / Seasonal Allergies"];
    return CONDITION_IMAGE_MAP["Localized Contact Dermatitis / Skin Allergy"];
  }
  if (lower.includes("chest") || lower.includes("costochondritis") || lower.includes("rib")) return CONDITION_IMAGE_MAP["Chest Wall Musculoskeletal Strain (Costochondritis)"];
  if (lower.includes("ankle") || lower.includes("sprain")) return CONDITION_IMAGE_MAP["Minor Inversion Ankle Sprain"];
  if (lower.includes("sinus")) return CONDITION_IMAGE_MAP["Acute Rhinosinusitis & Sinus Pressure"];
  if (lower.includes("rhinitis") || lower.includes("sneez") || lower.includes("pollen")) return CONDITION_IMAGE_MAP["Mild Allergic Rhinitis / Seasonal Allergies"];

  return null;
}

// Fallback SVG when no image matches (inline, no external calls)
const FallbackSVG = ({ color = "#3b7eff" }) => (
  <svg viewBox="0 0 200 120" xmlns="http://www.w3.org/2000/svg" style={{ width: "100%", height: "100%" }}>
    <rect width="200" height="120" fill={`${color}10`} rx="12" />
    <circle cx="100" cy="50" r="30" fill={`${color}20`} stroke={color} strokeWidth="1.5" />
    <path d="M100 30 v40 M80 50 h40" stroke={color} strokeWidth="3" strokeLinecap="round" />
    <text x="100" y="95" textAnchor="middle" fill={color} fontSize="10" fontFamily="Inter, sans-serif" opacity="0.7">
      Home Care
    </text>
  </svg>
);

/**
 * ConditionImage — displays a relevant medical illustration for a given condition.
 * @param {string} conditionName - The predicted_disease / canonical name
 * @param {object} style - Optional style overrides for the outer container
 * @param {string} className - Optional className
 */
export default function ConditionImage({ conditionName, style = {}, className = "" }) {
  const mapping = lookupCondition(conditionName);

  const containerStyle = {
    width: "100%",
    borderRadius: 16,
    overflow: "hidden",
    background: mapping ? `${mapping.color}08` : "rgba(59,126,255,0.05)",
    border: `1px solid ${mapping ? mapping.color : "#3b7eff"}18`,
    ...style,
  };

  if (!mapping) {
    return (
      <div className={className} style={{ ...containerStyle, padding: 16 }}>
        <FallbackSVG />
      </div>
    );
  }

  return (
    <div className={className} style={containerStyle}>
      <img
        src={mapping.src}
        alt={mapping.alt}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          display: "block",
        }}
        loading="lazy"
        onError={(e) => {
          // On broken image, replace with fallback SVG
          e.target.style.display = "none";
          e.target.parentElement.innerHTML = `<div style="padding:16px;width:100%;height:100%"><svg viewBox="0 0 200 120" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%"><rect width="200" height="120" fill="${mapping.color}10" rx="12"/><circle cx="100" cy="50" r="30" fill="${mapping.color}20" stroke="${mapping.color}" strokeWidth="1.5"/><path d="M100 30 v40 M80 50 h40" stroke="${mapping.color}" strokeWidth="3" strokeLinecap="round"/></svg></div>`;
        }}
      />
    </div>
  );
}
