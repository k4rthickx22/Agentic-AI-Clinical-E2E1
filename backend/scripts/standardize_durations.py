"""
Script to standardize treatment durations according to clinical guidelines and user instructions:
- Low-risk & mild conditions: 2–3 days (with re-evaluation note).
- Critical / High-risk / Systemic / Chronic: Immediate consultation with nearby doctor or hospital.
"""

import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "treatments.json")

# Explicit duration mappings based on clinical risk profile
DURATION_MAPPING = {
    # Low-risk / Mild acute conditions (2–3 days)
    "Viral Fever": "2–3 days (consult doctor if fever persists)",
    "Normal Fever": "2–3 days (consult doctor if fever persists)",
    "Common Cold": "2–3 days (consult doctor if symptoms worsen)",
    "Tension Headache": "2–3 days (consult doctor if persistent)",
    "Skin Allergy": "2–3 days (consult doctor if rash spreads or breathing affected)",
    "Gastroenteritis": "2–3 days (seek hospital care if dehydration develops)",
    "Knee Pain": "2–3 days (consult doctor/physiotherapist if persistent)",
    "Lower Back Pain": "2–3 days (consult doctor if pain persists)",
    "Shoulder Pain": "2–3 days (consult doctor if pain persists)",
    "Neck Pain": "2–3 days (consult doctor if pain persists)",
    "Ankle Sprain": "2–3 days (consult doctor/orthopedic specialist if unable to bear weight)",
    "Muscle Strain": "2–3 days (consult doctor if severe swelling or tear suspected)",
    "Acid Reflux": "2–3 days (consult doctor if symptoms persist or swallowing is difficult)",
    "Constipation": "2–3 days (consult doctor if no bowel movement occurs)",
    "Insomnia": "2–3 days (consult doctor if chronic sleep disturbance)",
    "Anxiety": "2–3 days (consult psychologist/doctor for long-term care)",
    "Haemorrhoids": "2–3 days (consult doctor/surgeon if bleeding occurs)",
    "Tennis Elbow": "2–3 days (consult physiotherapist/doctor)",
    "Plantar Fasciitis": "2–3 days (consult orthopedic specialist if pain persists)",
    "Conjunctivitis": "2–3 days (consult eye specialist if vision affected)",
    "Ear Infection": "2–3 days (consult ENT doctor for otoscopic examination)",
    "Sinusitis": "2–3 days (consult ENT doctor if facial swelling/high fever)",
    "Sinus Headache": "2–3 days (consult doctor if severe or fever develops)",
    "Migraine": "2–3 days acute relief (consult neurologist for prophylactic therapy)",
    "Vertigo": "2–3 days (consult ENT/neurologist for formal diagnostic maneuver)",
    "Irritable Bowel Syndrome": "2–3 days (consult gastroenterologist for individualized management)",
    "Prediabetes": "Consult physician/dietitian for formal 3-month lifestyle & metabolic plan",

    # Critical / High-Risk / Hospital / Emergency / Chronic conditions
    "Dengue Fever": "Immediate: Consult nearby hospital or clinic immediately for platelet monitoring",
    "Pneumonia": "Immediate: Consult nearby hospital or doctor immediately for chest assessment",
    "Bacterial Fever": "Immediate: Consult nearby doctor or clinic for clinical evaluation & prescription",
    "Influenza": "2–3 days (consult nearby doctor immediately if high fever or breathlessness)",
    "Bronchitis": "2–3 days (consult nearby doctor immediately if breathing difficulty occurs)",
    "Typhoid Fever": "Immediate: Consult nearby hospital or physician immediately for blood culture & treatment",
    "Malaria": "Immediate: Consult nearby clinic or hospital immediately for blood smear/RDT testing",
    "Tonsillitis": "Immediate: Consult nearby doctor for throat swab & appropriate antibiotic prescription",
    "UTI": "Immediate: Consult nearby doctor for urinalysis and targeted antibiotic prescription",
    "Cluster Headache": "Immediate: Consult nearby hospital/neurologist for high-flow oxygen & acute management",
    "Asthma": "Immediate: Use rescue inhaler; visit nearest hospital emergency department if breathless",
    "Hypertension": "Immediate: Consult doctor for prescription blood pressure management (Do not self-treat)",
    "Diabetes Type 1": "Immediate: Consult endocrinologist/hospital for insulin management (Emergency if ketones present)",
    "Diabetes Type 2": "Immediate: Consult doctor for glycemic management and HbA1c testing",
    "Hypothyroidism": "Immediate: Consult physician/endocrinologist for thyroid panel & levothyroxine prescription",
    "Hyperthyroidism": "Immediate: Consult endocrinologist for antithyroid regimen and cardiac monitoring",
    "Anemia": "Immediate: Consult doctor for complete blood count & iron deficiency evaluation",
    "Gastritis": "2–3 days (consult doctor/gastroenterologist if pain is severe or dark stools occur)",
    "Sciatica": "Immediate: Consult neurologist/spine specialist if weakness, numbness, or bladder changes occur",
    "Osteoarthritis": "Immediate: Consult rheumatologist/orthopedic specialist for comprehensive joint care plan",
    "Carpal Tunnel Syndrome": "Immediate: Consult orthopedic/hand specialist for nerve conduction study",
}


def standardize():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    updated_count = 0
    for disease, info in data.items():
        if disease in DURATION_MAPPING:
            old_dur = info.get("duration", "")
            new_dur = DURATION_MAPPING[disease]
            info["duration"] = new_dur
            updated_count += 1
            print(f"Updated {disease}: '{old_dur}' -> '{new_dur}'")
        else:
            # Default fallback for any other condition
            info["duration"] = "2–3 days (consult nearby doctor if symptoms persist)"
            updated_count += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nSuccessfully standardized {updated_count} diseases in treatments.json.")


if __name__ == "__main__":
    standardize()
