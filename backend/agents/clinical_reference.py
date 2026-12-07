"""
Clinical Reference Module — Central validated clinical data layer.

All agents use this module for:
- Age-group classification (Infant/Child/Adolescent/Adult/Elderly)
- Weight-based dose calculation with safety caps
- Duration validation against guideline data
- Drug safety checking (contraindications, age restrictions)
- Red-flag symptom detection
"""

from typing import Optional


# ─── Age Group Classification ────────────────────────────────────────────────

AGE_GROUPS = {
    "infant":      (0, 1),
    "child":       (1, 12),
    "adolescent":  (12, 18),
    "adult":       (18, 65),
    "elderly":     (65, 120),
}

def classify_age_group(age: Optional[int]) -> str:
    """Classify patient into clinical age group. Returns 'unknown' if age is None."""
    if age is None:
        return "unknown"
    if age < 1:
        return "infant"
    if age < 12:
        return "child"
    if age < 18:
        return "adolescent"
    if age < 65:
        return "adult"
    return "elderly"


def get_age_group_label(age: Optional[int]) -> str:
    """Human-readable label with age for prompts and display."""
    if age is None:
        return "Age not provided"
    group = classify_age_group(age)
    labels = {
        "infant": f"Infant ({age} {'months' if age < 1 else 'year'})",
        "child": f"Child ({age} years)",
        "adolescent": f"Adolescent ({age} years)",
        "adult": f"Adult ({age} years)",
        "elderly": f"Older Adult ({age} years)",
        "unknown": "Age not provided",
    }
    return labels.get(group, f"{age} years")


# ─── Weight-Based Dose Calculator ────────────────────────────────────────────

# Common pediatric dosing rules (mg/kg) per WHO/BNFc
PEDIATRIC_DOSE_RULES = {
    "paracetamol": {
        "dose_mg_per_kg": 15,
        "max_single_dose_mg": 500,
        "max_daily_dose_mg": 2000,  # 60mg/kg/day capped
        "frequency": "every 4–6 hours",
        "min_age_months": 1,
        "notes": "Use weight-based dosing. Max 4 doses in 24h.",
        "source": "WHO EML for Children / BNFc",
    },
    "ibuprofen": {
        "dose_mg_per_kg": 10,
        "max_single_dose_mg": 400,
        "max_daily_dose_mg": 1200,
        "frequency": "every 6–8 hours",
        "min_age_months": 3,
        "notes": "Avoid in children under 3 months. Use with food.",
        "source": "WHO EML for Children / BNFc",
    },
    "amoxicillin": {
        "dose_mg_per_kg": 25,
        "max_single_dose_mg": 500,
        "max_daily_dose_mg": 3000,
        "frequency": "every 8 hours",
        "min_age_months": 0,
        "notes": "Standard dose. High-dose (40–45 mg/kg) for resistant infections.",
        "source": "WHO EML for Children / AAP Guidelines",
    },
    "cetirizine": {
        "fixed_doses": {
            (2, 6): {"dose": "2.5mg", "frequency": "once daily"},
            (6, 12): {"dose": "5mg", "frequency": "once daily"},
            (12, 150): {"dose": "10mg", "frequency": "once daily"},
        },
        "min_age_months": 24,
        "notes": "Not recommended under 2 years. Use fixed doses by age band.",
        "source": "WHO EML / FDA Label",
    },
    "azithromycin": {
        "dose_mg_per_kg": 10,
        "max_single_dose_mg": 500,
        "max_daily_dose_mg": 500,
        "frequency": "once daily for 3–5 days",
        "min_age_months": 6,
        "notes": "Day 1: 10mg/kg. Days 2–5: 5mg/kg. Max 500mg/day.",
        "source": "WHO EML for Children / FDA Label",
    },
    "oral_rehydration_salts": {
        "fixed_doses": {
            (0, 2): {"dose": "50–100ml after each loose stool", "frequency": "as needed"},
            (2, 10): {"dose": "100–200ml after each loose stool", "frequency": "as needed"},
            (10, 150): {"dose": "200ml after each loose stool", "frequency": "as needed"},
        },
        "min_age_months": 0,
        "notes": "Safe at all ages. WHO formula preferred.",
        "source": "WHO Manual for Treatment of Diarrhea",
    },
}

# Drugs that are CONTRAINDICATED in children
PEDIATRIC_CONTRAINDICATED = {
    "aspirin": "CONTRAINDICATED in children under 16 — risk of Reye's syndrome (WHO/FDA/BNFc)",
    "codeine": "CONTRAINDICATED in children under 12 — risk of fatal respiratory depression (FDA Black Box Warning 2013)",
    "tramadol": "CONTRAINDICATED in children under 12 — risk of respiratory depression (FDA 2017)",
    "loperamide": "CONTRAINDICATED in children under 2 — risk of fatal ileus",
    "doxycycline": "AVOID in children under 8 — causes permanent tooth discoloration (except for malaria/rickettsial)",
    "tetracycline": "AVOID in children under 8 — causes permanent tooth discoloration",
    "ciprofloxacin": "Generally AVOID in children — risk of tendon and cartilage damage (use only if no alternative)",
    "metoclopramide": "AVOID in children under 1 year — high risk of extrapyramidal side effects",
}

# Drugs requiring dose adjustment in elderly
ELDERLY_CAUTIONS = {
    "ibuprofen": "⚠️ GERIATRIC: NSAIDs risk GI bleed and renal impairment in age >65. Use lowest dose, shortest time. Prefer Paracetamol.",
    "naproxen": "⚠️ GERIATRIC: NSAIDs risk GI bleed and renal impairment in age >65. Use lowest dose, shortest time. Prefer Paracetamol.",
    "diclofenac": "⚠️ GERIATRIC: NSAIDs risk GI bleed, renal and cardiovascular events in elderly. Prefer Paracetamol.",
    "chlorphenamine": "⚠️ GERIATRIC: Sedating antihistamines cause confusion and fall risk in elderly. Use Cetirizine/Loratadine instead.",
    "promethazine": "⚠️ GERIATRIC: Sedating antihistamines cause confusion and fall risk in elderly. Use Cetirizine/Loratadine instead.",
    "diphenhydramine": "⚠️ GERIATRIC: Sedating antihistamines cause confusion and fall risk in elderly. Use Cetirizine/Loratadine instead.",
    "codeine": "⚠️ GERIATRIC: Opioids increase fall risk and constipation in elderly. Avoid if possible.",
    "tramadol": "⚠️ GERIATRIC: Opioids increase fall risk and constipation in elderly. Avoid if possible.",
    "diazepam": "⚠️ GERIATRIC: Benzodiazepines significantly increase fall and fracture risk. Never use for insomnia in elderly.",
    "lorazepam": "⚠️ GERIATRIC: Benzodiazepines increase fall and fracture risk. Use lowest dose, shortest duration.",
    "alprazolam": "⚠️ GERIATRIC: Benzodiazepines increase fall and fracture risk. Avoid if possible.",
    "ciprofloxacin": "⚠️ GERIATRIC: Fluoroquinolones carry tendon rupture risk in elderly. Use with caution.",
    "levofloxacin": "⚠️ GERIATRIC: Fluoroquinolones carry tendon rupture risk in elderly. Use with caution.",
    "metformin": "⚠️ GERIATRIC: Check renal function (eGFR) before prescribing. Contraindicated if eGFR <30.",
}


def calculate_pediatric_dose(
    drug_name: str,
    weight_kg: Optional[float],
    age: Optional[int]
) -> dict:
    """
    Calculate weight-based pediatric dose.
    Returns dict with: dose, frequency, notes, warning, source, weight_required
    """
    drug_lower = drug_name.lower().replace("-", "").replace(" ", "_")

    # Find matching drug rule
    rule = None
    matched_key = None
    for key, r in PEDIATRIC_DOSE_RULES.items():
        if key in drug_lower or drug_lower in key:
            rule = r
            matched_key = key
            break

    if not rule:
        return {
            "dose": None,
            "frequency": None,
            "notes": f"No validated pediatric dosing data for {drug_name}. Consult pediatrician.",
            "warning": "PEDIATRIC_NO_DATA",
            "source": None,
            "weight_required": True,
        }

    # Check minimum age
    min_months = rule.get("min_age_months", 0)
    if age is not None:
        age_months = age * 12 if age >= 1 else age
        if age_months < min_months:
            return {
                "dose": None,
                "frequency": None,
                "notes": f"{drug_name} is not recommended for patients under {min_months} months.",
                "warning": "PEDIATRIC_AGE_TOO_YOUNG",
                "source": rule.get("source"),
                "weight_required": False,
            }

    # Fixed-dose drugs (age-band based, no weight needed)
    if "fixed_doses" in rule:
        if age is None:
            return {
                "dose": None,
                "frequency": None,
                "notes": f"Age is required for {drug_name} pediatric dosing (age-band based).",
                "warning": "AGE_REQUIRED",
                "source": rule.get("source"),
                "weight_required": False,
            }
        for (min_a, max_a), dose_info in rule["fixed_doses"].items():
            if min_a <= age < max_a:
                return {
                    "dose": dose_info["dose"],
                    "frequency": dose_info["frequency"],
                    "notes": rule.get("notes", ""),
                    "warning": None,
                    "source": rule.get("source"),
                    "weight_required": False,
                    "age_flag": "PEDIATRIC_DOSE_APPLIED",
                }
        return {
            "dose": None,
            "frequency": None,
            "notes": f"No age-band match for {drug_name} at age {age}.",
            "warning": "PEDIATRIC_NO_BAND",
            "source": rule.get("source"),
            "weight_required": False,
        }

    # Weight-based drugs
    if weight_kg is None:
        return {
            "dose": None,
            "frequency": rule.get("frequency"),
            "notes": f"⚖️ Weight is required for {drug_name} pediatric dosing ({rule['dose_mg_per_kg']}mg/kg).",
            "warning": "WEIGHT_REQUIRED",
            "source": rule.get("source"),
            "weight_required": True,
            "dose_formula": f"{rule['dose_mg_per_kg']}mg/kg (max {rule['max_single_dose_mg']}mg per dose)",
        }

    # Calculate dose
    raw_dose = rule["dose_mg_per_kg"] * weight_kg
    capped_dose = min(round(raw_dose), rule["max_single_dose_mg"])

    return {
        "dose": f"{capped_dose}mg",
        "frequency": rule.get("frequency"),
        "notes": f"Dose: {rule['dose_mg_per_kg']}mg/kg × {weight_kg}kg = {round(raw_dose)}mg → capped at {capped_dose}mg. {rule.get('notes', '')}",
        "warning": None,
        "source": rule.get("source"),
        "weight_required": False,
        "age_flag": "PEDIATRIC_DOSE_APPLIED",
    }


def check_drug_safety(
    drug_name: str,
    age: Optional[int],
    conditions: str = "",
    allergies: str = ""
) -> list[str]:
    """
    Return list of safety warnings for the given drug + patient profile.
    Empty list = safe to proceed.
    """
    warnings = []
    drug_lower = drug_name.lower()
    age_group = classify_age_group(age)

    # Pediatric contraindications
    if age_group in ("infant", "child"):
        for drug_key, warning in PEDIATRIC_CONTRAINDICATED.items():
            if drug_key in drug_lower:
                warnings.append(f"🚫 {warning}")

    # Elderly cautions
    if age_group == "elderly":
        for drug_key, warning in ELDERLY_CAUTIONS.items():
            if drug_key in drug_lower:
                warnings.append(warning)

    # Pregnancy check
    cond_lower = (conditions or "").lower()
    if "pregnant" in cond_lower or "pregnancy" in cond_lower:
        preg_contraindicated = {
            "ibuprofen": "🚫 Ibuprofen CONTRAINDICATED in pregnancy (especially 3rd trimester) — premature ductus arteriosus closure",
            "naproxen": "🚫 NSAIDs CONTRAINDICATED in pregnancy — risk of fetal harm",
            "doxycycline": "🚫 Doxycycline CONTRAINDICATED in pregnancy — teratogenic",
            "tetracycline": "🚫 Tetracycline CONTRAINDICATED in pregnancy — teratogenic",
            "methotrexate": "🚫 Methotrexate CONTRAINDICATED in pregnancy — abortifacient",
            "warfarin": "🚫 Warfarin CONTRAINDICATED in pregnancy — teratogenic",
            "isotretinoin": "🚫 Isotretinoin CONTRAINDICATED in pregnancy — severe teratogen",
        }
        for drug_key, warning in preg_contraindicated.items():
            if drug_key in drug_lower:
                warnings.append(warning)

    # Allergy check
    allergy_lower = (allergies or "").lower()
    if "penicillin" in allergy_lower and any(d in drug_lower for d in ["amoxicillin", "ampicillin", "penicillin"]):
        warnings.append("🚫 PENICILLIN ALLERGY — Do not use Amoxicillin or other penicillins. Use Azithromycin as alternative.")
    if "sulfa" in allergy_lower and any(d in drug_lower for d in ["sulfamethoxazole", "trimethoprim", "cotrimoxazole"]):
        warnings.append("🚫 SULFA ALLERGY — Do not use Trimethoprim-Sulfamethoxazole.")
    if "nsaid" in allergy_lower and any(d in drug_lower for d in ["ibuprofen", "naproxen", "diclofenac", "aspirin"]):
        warnings.append("🚫 NSAID ALLERGY — Do not use NSAIDs. Use Paracetamol instead.")

    # Kidney disease check
    if any(k in cond_lower for k in ["kidney", "renal", "ckd", "dialysis"]):
        renal_drugs = {
            "ibuprofen": "⚠️ NSAIDs worsen renal function — avoid in kidney disease",
            "naproxen": "⚠️ NSAIDs worsen renal function — avoid in kidney disease",
            "metformin": "⚠️ Metformin contraindicated if eGFR <30 — risk of lactic acidosis",
            "nitrofurantoin": "⚠️ Nitrofurantoin ineffective and toxic in severe renal impairment",
        }
        for drug_key, warning in renal_drugs.items():
            if drug_key in drug_lower:
                warnings.append(warning)

    # Liver disease check
    if any(k in cond_lower for k in ["liver", "hepat", "cirrhosis"]):
        if "paracetamol" in drug_lower:
            warnings.append("⚠️ Paracetamol + Liver Disease: Max 2g/day in hepatic impairment. Avoid in severe liver failure.")

    return warnings


# ─── Red Flag Symptom Detection ──────────────────────────────────────────────

RED_FLAG_SYMPTOMS = [
    {
        "keywords": ["chest pain", "chest tightness", "chest pressure", "crushing chest", "left chest", "left chest pressure", "crushing left chest", "pressure in center of chest"],
        "condition": "Possible acute cardiac event / acute coronary syndrome",
        "action": "Seek emergency care immediately. Call emergency services.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["difficulty breathing", "cannot breathe", "breathless at rest", "gasping", "suffocating", "spo2 8", "spo2 90", "spo2 91", "spo2 92", "oxygen level 90", "oxygen level 92"],
        "condition": "Acute respiratory distress / Hypoxia",
        "action": "Seek emergency care immediately. Administer supplemental oxygen if available.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["sudden severe headache", "worst headache of life", "worst headache of my life", "thunderclap headache", "thunderclap"],
        "condition": "Possible subarachnoid hemorrhage",
        "action": "Call emergency services immediately.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["face drooping", "arm weakness", "speech slurred", "slurred speech", "sudden numbness one side", "difficulty speaking", "sudden weakness on one side", "weakness on the right side", "weakness on the left side"],
        "condition": "Possible stroke — FAST protocol",
        "action": "Call emergency services NOW. Time = Brain.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["blood in vomit", "vomiting blood", "throwing up blood"],
        "condition": "Upper GI bleeding",
        "action": "Seek emergency evaluation immediately.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["blood in stool", "black stool", "melena", "bloody stool"],
        "condition": "Possible GI bleeding",
        "action": "Seek urgent medical evaluation.",
        "level": "URGENT",
    },
    {
        "keywords": ["confusion", "altered consciousness", "disoriented", "sudden severe confusion"],
        "condition": "Altered mental status / Sepsis risk",
        "action": "Seek urgent medical evaluation. May indicate serious systemic illness.",
        "level": "URGENT",
    },
    {
        "keywords": ["stiff neck", "photophobia", "high fever stiff neck", "neck stiffness with headache"],
        "condition": "Possible meningitis",
        "action": "Seek emergency care immediately.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["swelling throat", "tongue swelling", "swelling of tongue", "cannot swallow", "anaphylaxis", "swelling of the lips", "swelling of lips", "lip and tongue", "lips and tongue"],
        "condition": "Possible anaphylactic reaction / Airway compromise",
        "action": "Use EpiPen if available. Call emergency services immediately.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["bleeding gums", "nose bleed", "petechiae", "red spots on skin", "bleeding behind eyes"],
        "condition": "Hemorrhagic diathesis / Severe Dengue warning sign",
        "action": "Seek immediate emergency clinical evaluation and platelet monitoring.",
        "level": "URGENT",
    },
    {
        "keywords": ["bp 180", "bp 190", "bp 200", "180/110", "190/110", "200/120"],
        "condition": "Hypertensive urgency / crisis",
        "action": "Immediate physician assessment to evaluate end-organ status.",
        "level": "EMERGENCY",
    },
    {
        "keywords": ["fainted", "fainting", "passed out", "loss of consciousness"],
        "condition": "Syncope / Transient loss of consciousness",
        "action": "Urgent medical evaluation to rule out cardiac arrhythmia or neurological etiology.",
        "level": "URGENT",
    }
]


def detect_red_flags(symptoms_text: str) -> list[dict]:
    """
    Scan symptom text for red-flag patterns respecting clause-level negation.
    Returns list of {condition, action, level} dicts.
    """
    text_lower = symptoms_text.lower()
    NEGATION_TERMS = ("no ", "not ", "denies ", "denied ", "negative for ", "without ", "don't have ", "dont have ", "never had ", "zero ")

    def _is_negated(kw: str) -> bool:
        idx = text_lower.find(kw)
        if idx == -1:
            return False
        preceding = text_lower[:idx]
        last_boundary = max(
            preceding.rfind(","), preceding.rfind(";"), preceding.rfind("."),
            preceding.rfind(" but "), preceding.rfind(" reports "), preceding.rfind(" however "), preceding.rfind(" and ")
        )
        if last_boundary != -1:
            preceding = preceding[last_boundary:]
        preceding_words = preceding.split()[-4:]
        preceding_str = " " + " ".join(preceding_words) + " "
        return any(neg in preceding_str for neg in NEGATION_TERMS)

    flags = []
    for rf in RED_FLAG_SYMPTOMS:
        for kw in rf["keywords"]:
            if kw in text_lower and not _is_negated(kw):
                flags.append({
                    "condition": rf["condition"],
                    "action": rf["action"],
                    "level": rf["level"],
                })
                break
    return flags


# ─── Conservative Supportive Home-Care Plans ─────────────────────────────────

SUPPORTIVE_CARE_GUIDANCE = {
    "Common Cold": {
        "home_care": [
            "Maintain liberal oral hydration (warm water, herbal teas, broths).",
            "Adequate rest to support natural immune response.",
            "Steam inhalation (5–10 mins twice daily) to relieve nasal congestion.",
            "Warm saline gargling for scratchy throat discomfort."
        ],
        "warning_signs": "Fever exceeding 102°F (>38.9°C), severe earache, or symptoms persisting past 7–10 days without improvement.",
        "expected_course": "Typically resolves spontaneously within 5 to 7 days."
    },
    "Viral Fever": {
        "home_care": [
            "Bed rest and plenty of oral fluids/electrolytes (ORS, tender coconut water).",
            "Light, easily digestible, home-cooked meals.",
            "Lukewarm water sponging if temperature is uncomfortably elevated.",
            "Avoid heavy physical exertion."
        ],
        "warning_signs": "Persistent fever >3 days, rash, extreme lethargy, breathing difficulty, or persistent vomiting.",
        "expected_course": "Expected resolution in 3–5 days with supportive care."
    },
    "Normal Fever": {
        "home_care": [
            "Rest, adequate hydration, and temperature monitoring at home.",
            "Light clothing and well-ventilated room."
        ],
        "warning_signs": "Fever rising above 102°F or lasting more than 3 days.",
        "expected_course": "Mild transient fever expected to subside in 24–48 hours."
    },
    "Gastritis": {
        "home_care": [
            "Eat smaller, more frequent, evenly spaced meals — avoid long fasting or heavy meals.",
            "Eliminate mucosal irritants: avoid deeply fried, oily, spicy, acidic foods, citrus fruits, and carbonated sodas.",
            "Remain upright for at least 2 to 3 hours after eating — avoid lying down immediately after meals.",
            "Elevate head of bed by 6 to 8 inches (15 to 20 cm) using a wedge cushion.",
            "Completely avoid smoking and alcohol, both of which erode the protective gastric lining.",
            "Practice daily relaxation techniques (slow diaphragmatic breathing, meditation)."
        ],
        "warning_signs": "Black tarry stools, vomiting blood or coffee-ground material, severe unrelenting abdominal pain, or unintentional weight loss.",
        "expected_course": "Symptom improvement usually observed within 48 to 72 hours of dietary changes."
    },
    "Gastroenteritis": {
        "home_care": [
            "Drink Oral Rehydration Solution (ORS) and clean fluids in small frequent sips to maintain optimal hydration.",
            "Adopt the gentle BRAT diet (Bananas, Rice, Applesauce, Toast) once oral intake is tolerated.",
            "Avoid dairy products, high-fat foods, spicy dishes, and caffeinated beverages until fully recovered.",
            "Wash hands rigorously with soap and water after every bathroom visit."
        ],
        "warning_signs": "Inability to keep fluids down for over 12 hours, signs of severe dehydration, high fever >102°F, or blood in stool.",
        "expected_course": "Typically resolves within 2 to 4 days with adequate fluid replacement."
    },
    "Acid Reflux": {
        "home_care": [
            "Eat smaller, more frequent meals rather than large heavy dinners.",
            "Avoid lying down for at least 2–3 hours after eating.",
            "Elevate head of bed by 6 inches if nighttime reflux occurs.",
            "Limit spicy, greasy foods, caffeine, carbonated drinks, and late-night snacking."
        ],
        "warning_signs": "Difficulty or pain swallowing, unexplained weight loss, or vomiting blood.",
        "expected_course": "Symptom improvement typically observed within 24–48 hours of dietary changes."
    },
    "Constipation": {
        "home_care": [
            "Increase dietary fiber gradually (whole grains, vegetables, fruits like papaya/prunes).",
            "Drink at least 2 to 2.5 liters of water daily.",
            "Engage in regular light physical activity (walking).",
            "Do not ignore the natural urge to defecate."
        ],
        "warning_signs": "Severe abdominal pain, vomiting, or no bowel movement for over 4 days.",
        "expected_course": "Stool softening usually within 24–72 hours."
    },
    "Insomnia": {
        "home_care": [
            "Maintain a consistent sleep and wake schedule every day.",
            "Avoid screens (phone/computer/TV) for at least 1 hour before bed.",
            "Keep bedroom dark, quiet, and comfortably cool.",
            "Avoid caffeine or heavy meals within 6 hours of bedtime."
        ],
        "warning_signs": "Chronic severe daytime impairment or unrefreshing sleep persisting over 3 weeks.",
        "expected_course": "Sleep quality generally improves within 1–2 weeks of sleep hygiene consistency."
    }
}


def get_supportive_care_plan(disease: str, symptoms: str = "") -> dict:
    """Return structured supportive care recommendations for the given disease."""
    for key, val in SUPPORTIVE_CARE_GUIDANCE.items():
        if key.lower() in disease.lower() or disease.lower() in key.lower():
            return val

    # Default conservative guidance
    return {
        "home_care": [
            "Adequate rest and proper hydration with balanced nutrition.",
            "Monitor symptoms daily at home.",
            "Avoid self-prescribing antibiotics or duplicate OTC medications."
        ],
        "warning_signs": "Sudden worsening, high fever, shortness of breath, or persistent pain.",
        "expected_course": "Depends on individual clinical response."
    }



# ─── Infant Safety Rules ─────────────────────────────────────────────────────

def check_infant_safety(age: Optional[int], symptoms_text: str) -> Optional[str]:
    """Check for infant-specific emergency rules."""
    if age is not None and age < 1:
        text_lower = symptoms_text.lower()
        if any(kw in text_lower for kw in ["fever", "temperature", "hot"]):
            return "🚨 INFANT UNDER 1 YEAR WITH FEVER — All febrile infants under 3 months require IMMEDIATE emergency evaluation. Infants 3–12 months with fever >38.5°C also need urgent assessment."
    return None


# ─── Confidence Level Mapping ─────────────────────────────────────────────────

def confidence_to_label(score: float) -> str:
    """Convert raw ML probability to clinical confidence label."""
    if score >= 0.80:
        return "High"
    if score >= 0.50:
        return "Moderate"
    if score >= 0.25:
        return "Low"
    return "Very Low"


def confidence_to_description(score: float) -> str:
    """Human-readable confidence description for display."""
    label = confidence_to_label(score)
    descriptions = {
        "High": "The AI model has high confidence in this prediction based on symptom pattern matching.",
        "Moderate": "The AI model has moderate confidence. Consider clinical correlation and follow-up questions.",
        "Low": "The AI model has low confidence. Additional clinical information may improve accuracy.",
        "Very Low": "The AI model has very low confidence. This requires clinical evaluation for accurate diagnosis.",
    }
    return descriptions.get(label, "")


# ─── Diagnostic Lab / Blood Test Recommendations ─────────────────────────────

DIAGNOSTIC_LAB_TESTS = {
    "Bacterial Fever": {
        "required": True,
        "tests": [
            "Complete Blood Count (CBC) with Differential (WBC & Neutrophil count)",
            "C-Reactive Protein (CRP) / Erythrocyte Sedimentation Rate (ESR)",
            "Blood Culture & Sensitivity (if high fever >103°F or chills present)"
        ],
        "rationale": "Essential to confirm bacterial etiology, differentiate from viral infections, evaluate infection severity, and guide targeted antimicrobial therapy.",
        "urgency": "Urgent — Take at a nearby hospital or accredited diagnostic center within 12–24 hours",
        "facility": "Nearby hospital or diagnostic laboratory"
    },
    "Dengue Fever": {
        "required": True,
        "tests": [
            "Complete Blood Count (CBC) with Daily Platelet Count & Hematocrit (HCT)",
            "Dengue NS1 Antigen Test (Day 1–5 of fever)",
            "Dengue IgM & IgG Antibody Test (Day 5+ of fever)"
        ],
        "rationale": "Serial platelet and hematocrit monitoring is mandatory to detect thrombocytopenia and plasma leakage early, preventing severe dengue shock or hemorrhagic complications.",
        "urgency": "Immediate & Daily — Hospital or clinical diagnostic center",
        "facility": "Nearest hospital or clinical laboratory"
    },
    "Typhoid Fever": {
        "required": True,
        "tests": [
            "Blood Culture & Sensitivity (Gold standard for Salmonella Typhi)",
            "Typhidot IgM Rapid Test / Widal Test",
            "Complete Blood Count (CBC — checks for leukopenia / eosinopenia)"
        ],
        "rationale": "Mandatory to isolate Salmonella Typhi and identify antibiotic resistance patterns before initiating or changing antibiotic therapy.",
        "urgency": "Prompt — Within 24 hours at a nearby diagnostic center or hospital",
        "facility": "Nearby clinical laboratory or hospital"
    },
    "Malaria": {
        "required": True,
        "tests": [
            "Peripheral Blood Smear (Thick and Thin smear for Malarial Parasite - MP)",
            "Rapid Diagnostic Test (RDT) for Plasmodium Falciparum / Vivax",
            "Complete Blood Count (CBC)"
        ],
        "rationale": "Definitive species identification is legally and clinically required before administering specific antimalarial regimens (e.g. ACT vs Chloroquine).",
        "urgency": "Immediate (Same day) — Visit nearby primary health center, clinic, or hospital",
        "facility": "Nearby clinic or hospital laboratory"
    },
    "Pneumonia": {
        "required": True,
        "tests": [
            "Complete Blood Count (CBC with WBC differential)",
            "Serum C-Reactive Protein (CRP)",
            "Sputum Culture & Gram Stain",
            "Chest X-Ray (PA View)"
        ],
        "rationale": "Required to assess systemic inflammatory response, identify bacterial pathogens, and confirm lobar or bronchopneumonic consolidation.",
        "urgency": "Immediate — Visit a nearby hospital or diagnostic imaging center today",
        "facility": "Nearby hospital or diagnostic imaging facility"
    },
    "UTI": {
        "required": True,
        "tests": [
            "Urinalysis (Urine Routine & Microscopic for pus cells, RBCs, bacteria)",
            "Urine Culture & Sensitivity (clean-catch midstream sample)"
        ],
        "rationale": "Identifies the specific causative organism (e.g. E. coli) and ensures the prescribed antibiotic is effective without causing resistance.",
        "urgency": "Within 24 hours — At a nearby clinic or diagnostic lab",
        "facility": "Nearby diagnostic center or clinic"
    },
    "Diabetes Type 2": {
        "required": True,
        "tests": [
            "Fasting Plasma Glucose (FPG)",
            "HbA1c (Glycated Hemoglobin — 3-month glycemic average)",
            "Postprandial Blood Sugar (PPBS)"
        ],
        "rationale": "Essential for accurate diagnosis, staging glycemic control, and adjusting oral hypoglycemic medications.",
        "urgency": "Within 3–5 days — Schedule at a nearby diagnostic laboratory",
        "facility": "Nearby diagnostic laboratory or clinic"
    },
    "Diabetes Type 1": {
        "required": True,
        "tests": [
            "Fasting & Random Blood Glucose",
            "HbA1c",
            "Serum & Urine Ketones (Immediate check if unwell or nauseous)",
            "Serum C-Peptide & Islet Autoantibody Panel (for initial diagnosis)"
        ],
        "rationale": "Critical to monitor insulin dosing and immediately detect Diabetic Ketoacidosis (DKA).",
        "urgency": "Immediate if ketones suspected; routine within 48 hours",
        "facility": "Nearby hospital or endocrinology center"
    },
    "Prediabetes": {
        "required": True,
        "tests": [
            "Fasting Plasma Glucose (FPG)",
            "Oral Glucose Tolerance Test (OGTT)",
            "HbA1c (Glycated Hemoglobin)"
        ],
        "rationale": "Evaluates insulin resistance and progression risk towards Type 2 Diabetes.",
        "urgency": "Within 1 week — Nearby laboratory",
        "facility": "Nearby diagnostic laboratory"
    },
    "Anemia": {
        "required": True,
        "tests": [
            "Complete Blood Count (CBC — Hemoglobin, Hematocrit, MCV, MCH, MCHC)",
            "Serum Ferritin, Serum Iron, and Total Iron Binding Capacity (TIBC)",
            "Peripheral Blood Smear Examination"
        ],
        "rationale": "Quantifies severity of anemia and differentiates iron-deficiency anemia from thalassemia, vitamin B12 deficiency, or chronic illness anemia.",
        "urgency": "Within 48–72 hours — Nearby diagnostic laboratory",
        "facility": "Nearby diagnostic laboratory"
    },
    "Hypothyroidism": {
        "required": True,
        "tests": [
            "Thyroid Panel (Serum TSH, Free T4, Free T3)",
            "Anti-TPO Antibodies (if autoimmune Hashimoto's thyroiditis suspected)"
        ],
        "rationale": "Accurate TSH quantification is required to determine exact levothyroxine replacement dosage.",
        "urgency": "Within 3–5 days — Nearby diagnostic laboratory",
        "facility": "Nearby diagnostic laboratory"
    },
    "Hyperthyroidism": {
        "required": True,
        "tests": [
            "Serum TSH, Free T3, Free T4",
            "TSH Receptor Antibodies (TRAb) / Thyroid Ultrasound"
        ],
        "rationale": "Evaluates degree of thyrotoxicosis to guide antithyroid drug dosing and prevent cardiac arrhythmia.",
        "urgency": "Within 48 hours — Nearby clinical center",
        "facility": "Nearby hospital or endocrine clinic"
    },
    "Tonsillitis": {
        "required": True,
        "tests": [
            "Rapid Antigen Strep Test (RADT) or Throat Swab Culture",
            "Complete Blood Count (CBC — if high fever >102°F or systemic signs present)"
        ],
        "rationale": "Required to differentiate Group A Streptococcus from viral tonsillitis, avoiding unnecessary antibiotics while preventing rheumatic fever.",
        "urgency": "Within 24 hours — At a nearby clinic or ENT specialist",
        "facility": "Nearby ENT clinic or hospital"
    },
    "Gastroenteritis": {
        "required": True,
        "tests": [
            "Stool Routine Examination & Stool Culture (if blood/mucus in stool or fever >38.5°C)",
            "Serum Electrolytes (Sodium, Potassium, Chloride — if vomiting/dehydrated)"
        ],
        "rationale": "Detects invasive bacterial dysentery (Shigella/Campylobacter) and checks for dangerous electrolyte imbalances caused by fluid loss.",
        "urgency": "Prompt (within 24 hours) — Especially if unable to retain fluids",
        "facility": "Nearby hospital or clinical laboratory"
    },
    "Hypertension": {
        "required": True,
        "tests": [
            "Serum Creatinine & Estimated GFR (Kidney function)",
            "Serum Electrolytes (Sodium, Potassium)",
            "Fasting Lipid Profile & Blood Glucose",
            "Urine Albumin-to-Creatinine Ratio (UACR)"
        ],
        "rationale": "Screening for target organ damage and secondary causes of hypertension per clinical cardiology guidelines.",
        "urgency": "Routine — Within 1–2 weeks at a nearby clinic or laboratory",
        "facility": "Nearby diagnostic laboratory"
    },
    "Haemorrhoids": {
        "required": True,
        "tests": [
            "Complete Blood Count (CBC — checks for anemia secondary to rectal bleeding)",
            "Fecal Occult Blood Test (FOBT) / Proctoscopy"
        ],
        "rationale": "Ensures chronic rectal blood loss has not caused significant anemia and rules out proximal colonic pathology.",
        "urgency": "Within 1 week — Consult nearby doctor or diagnostic lab",
        "facility": "Nearby surgical clinic or laboratory"
    },
}


def get_recommended_lab_tests(disease: str, symptoms: str = "") -> dict:
    """
    Evaluates whether diagnostic blood/lab tests are clinically indicated.
    Only recommends tests when medically necessary (e.g. bacterial infections, fevers, endocrine, metabolic).
    For mild self-limiting viral colds, explicitly advises that routine blood tests are not required.
    """
    d_lower = disease.lower()
    s_lower = symptoms.lower()

    # Check exact/partial disease matches in lookup
    for d_key, data in DIAGNOSTIC_LAB_TESTS.items():
        if d_key.lower() in d_lower or d_lower in d_key.lower():
            return {
                "required": True,
                "disease": d_key,
                "tests": data["tests"],
                "rationale": data["rationale"],
                "urgency": data["urgency"],
                "facility": data["facility"],
            }

    # Heuristic checks based on symptoms text
    if any(k in s_lower for k in ["bacterial", "yellow sputum", "green sputum", "purulent", "high fever shivering", "fever 4 days", "fever 5 days"]):
        return {
            "required": True,
            "disease": disease,
            "tests": [
                "Complete Blood Count (CBC) with Differential",
                "C-Reactive Protein (CRP)"
            ],
            "rationale": "Persistent high fever or purulent symptoms warrant a blood test at a nearby clinic to differentiate bacterial infection from viral illness.",
            "urgency": "Within 24–48 hours at a nearby diagnostic center",
            "facility": "Nearby hospital or diagnostic laboratory"
        }

    if any(k in s_lower for k in ["bleeding gums", "petechiae", "red spots on skin"]):
        return {
            "required": True,
            "disease": "Vector-Borne / Hemorrhagic Evaluation",
            "tests": [
                "Complete Blood Count (CBC) with Platelet Count",
                "Dengue NS1 Antigen & IgM/IgG",
                "Coagulation Profile (PT/INR)"
            ],
            "rationale": "Bleeding manifestations require immediate laboratory platelet and coagulation evaluation to rule out hemorrhagic fevers.",
            "urgency": "Immediate (Emergency) — Nearest hospital laboratory",
            "facility": "Nearest hospital emergency laboratory"
        }

    # Low-risk / Mild self-limiting conditions
    return {
        "required": False,
        "disease": disease,
        "tests": [],
        "rationale": "No routine blood tests are required for this mild presentation. Follow symptomatic supportive care.",
        "urgency": "Not required unless fever exceeds 102°F or persists past 3 days",
        "facility": "None at this stage"
    }

