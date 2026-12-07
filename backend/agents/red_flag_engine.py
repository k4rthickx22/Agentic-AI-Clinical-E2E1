"""
RedFlagEngine — Phase 4 Multi-Domain Clinical Red-Flag & Emergency Detection Engine.

Deterministic, multi-domain clinical emergency evaluation layer.
Consumes structured patient findings, vital measurements, chief complaints,
and answers from clinical inquiry to identify life-threatening conditions.
"""

from typing import Dict, Any, List, Optional
import re


class RedFlagEngine:
    """Dedicated deterministic clinical red-flag & emergency detection engine."""

    # Comprehensive multi-domain red flag knowledge base
    RED_FLAG_PATTERNS = {
        "cardiac": {
            "keywords": [
                "crushing chest", "pressure in chest", "squeezing chest", "chest pain radiating",
                "radiating to left arm", "radiating to jaw", "radiating to my jaw", "radiating to my left arm",
                "radiating to arm", "radiating to neck", "radiating to back",
                "chest tightness with sweating", "cold sweat with chest pain", "chest pain with dizziness",
                "crushing retrosternal", "angina", "cardiac arrest", "myocardial infarction",
                "cold sweating", "cold sweat", "chest pressure", "severe crushing chest pain", "crushing chest pain",
                "chest pain radiating to left arm", "chest pain with shortness of breath", "crushing pain in chest"
            ],
            "category": "cardiac",
            "severity": "CRITICAL",
            "message": "🚨 Possible Acute Coronary Syndrome / Cardiac Emergency. Seek immediate emergency medical care (Call 911 / 108 / local emergency services)."
        },
        "ocular_emergency": {
            "keywords": [
                "severe eye pain with vision loss", "sudden loss of vision", "halos around lights with severe eye pain",
                "acute angle closure glaucoma", "penetrating eye injury", "severe ocular trauma with bleeding"
            ],
            "category": "ocular_emergency",
            "severity": "CRITICAL",
            "message": "🚨 Acute Ophthalmic Emergency (e.g. Acute Angle-Closure Glaucoma or Retinal/Globe Emergency). Immediate emergency ophthalmology evaluation required to prevent permanent vision loss."
        },
        "neurological": {
            "keywords": [
                "thunderclap headache", "worst headache of my life", "worst headache of life",
                "sudden severe headache in seconds", "sudden explosive headache",
                "slurred speech", "facial droop", "one sided weakness", "hemiparesis",
                "weakness on the right side", "weakness on the left side", "sudden weakness",
                "loss of consciousness", "sudden confusion", "unresponsive", "seizure", "convulsions",
                "neck stiffness with fever", "stiff neck with high fever and headache"
            ],
            "category": "neurological",
            "severity": "CRITICAL",
            "message": "🚨 Critical Neurological Warning (Possible Subarachnoid Hemorrhage, Acute Stroke, or Meningitis). Seek immediate emergency medical attention."
        },
        "respiratory": {
            "keywords": [
                "severe shortness of breath", "gasping for air", "stridor", "unable to speak full sentences",
                "blue lips", "blue fingers", "cyanosis", "severe respiratory distress", "choking",
                "coughing up large amounts of blood", "massive hemoptysis"
            ],
            "category": "respiratory",
            "severity": "CRITICAL",
            "message": "🚨 Severe Respiratory Distress detected. Immediate supplemental oxygen and emergency medical intervention required."
        },
        "anaphylaxis": {
            "keywords": [
                "swollen tongue", "swollen lips and throat", "throat closing", "difficulty swallowing and breathing",
                "swelling of lips", "swelling of tongue", "swelling of lips and tongue", "swollen lips",
                "anaphylaxis", "severe allergic reaction with breathing difficulty", "stridor after sting", "stridor after food",
                "difficulty breathing after a bee sting", "bee sting"
            ],
            "category": "anaphylaxis",
            "severity": "CRITICAL",
            "message": "🚨 Suspected Acute Anaphylaxis / Airway Compromise. Immediate epinephrine and emergency department transport required."
        },
        "hemorrhagic_dengue": {
            "keywords": [
                "vomiting blood", "hematemesis", "black tarry stools", "melena", "fresh blood in vomit",
                "bleeding from gums with high fever", "petechiae with extreme lethargy", "dengue warning signs",
                "severe abdominal pain with persistent vomiting and fever", "bleeding spontaneously"
            ],
            "category": "hemorrhagic",
            "severity": "HIGH",
            "message": "🚨 High-Risk Bleeding / Severe Dengue Warning Signs detected. Immediate hospital admission and platelet/CBC monitoring required."
        },
        "surgical_abdomen": {
            "keywords": [
                "rigid abdomen", "board like abdomen", "rebound tenderness", "severe right lower quadrant pain",
                "sharp localized right lower abdomen", "acute appendicitis signs", "peritonitis",
                "testicular torsion", "sudden severe testicular pain with swelling", "incarcerated hernia"
            ],
            "category": "surgical",
            "severity": "CRITICAL",
            "message": "🚨 Acute Surgical Abdomen / Urological Emergency suspected. Immediate surgical evaluation at an emergency center required."
        },
        "cauda_equina": {
            "keywords": [
                "saddle anesthesia", "loss of bladder control with back pain", "urinary retention with back pain",
                "fecal incontinence with severe back pain", "bilateral leg numbness with urinary retention",
                "loss of bowel or bladder control", "numbness in the groin with back pain", "saddle numbness"
            ],
            "category": "spinal_emergency",
            "severity": "CRITICAL",
            "message": "🚨 Suspected Cauda Equina Syndrome (Spinal Cord Emergency). Immediate neurosurgical / emergency evaluation required."
        }
    }

    def evaluate(
        self,
        raw_text: str,
        structured_symptoms: Optional[Dict[str, Any]] = None,
        measurements: Optional[Dict[str, Any]] = None,
        intake_answers: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Evaluates raw text, structured findings, vitals, and inquiry answers for emergency red flags.
        """
        raw_text = (raw_text or "").lower()
        structured_symptoms = structured_symptoms or {}
        measurements = measurements or {}
        intake_answers = intake_answers or {}

        triggers_found: List[str] = []
        evidence_found: List[str] = []
        highest_severity = "NONE"
        dominant_category = "none"
        dominant_message = ""

        # ── 1. Objective Vital Measurements Screening ─────────────────────────
        # A. Hypoxia
        spo2 = measurements.get("spo2_percent")
        if spo2 is not None and isinstance(spo2, (int, float)):
            if spo2 < 90:
                triggers_found.append(f"Critical Hypoxia (SpO2: {spo2}%)")
                evidence_found.append(f"Objective pulse oximetry reading indicates severe oxygen desaturation ({spo2}% < 90%).")
                highest_severity = "CRITICAL"
                dominant_category = "respiratory"
                dominant_message = "🚨 Severe Hypoxia (SpO2 < 90%). Immediate oxygen therapy and emergency medical care required."
            elif spo2 < 93:
                triggers_found.append(f"Hypoxia (SpO2: {spo2}%)")
                evidence_found.append(f"Objective pulse oximetry reading indicates abnormal oxygenation ({spo2}% < 93%).")
                if highest_severity != "CRITICAL":
                    highest_severity = "HIGH"
                    dominant_category = "respiratory"
                    dominant_message = "⚠️ Significant Hypoxia (SpO2 < 93%). Prompt clinical medical evaluation required."

        # B. Hypertensive Emergency
        bp_sys = measurements.get("bp_systolic")
        bp_dia = measurements.get("bp_diastolic")
        if (bp_sys and bp_sys >= 180) or (bp_dia and bp_dia >= 120):
            has_organ_symptoms = any(kw in raw_text for kw in ["headache", "chest pain", "blurred vision", "dizziness", "shortness of breath", "confusion"])
            if has_organ_symptoms:
                triggers_found.append(f"Hypertensive Crisis / Emergency (BP: {bp_sys}/{bp_dia} mmHg with end-organ symptoms)")
                evidence_found.append(f"Blood pressure {bp_sys}/{bp_dia} mmHg exceeds critical hypertensive threshold (180/120) with acute neurological or cardiac symptoms.")
                highest_severity = "CRITICAL"
                dominant_category = "cardiovascular"
                dominant_message = "🚨 Hypertensive Emergency (BP > 180/120 with active symptoms). Immediate emergency department evaluation required."
            else:
                triggers_found.append(f"Severe Hypertensive Urgency (BP: {bp_sys}/{bp_dia} mmHg)")
                evidence_found.append(f"Marked hypertension ({bp_sys}/{bp_dia} mmHg) requires urgent medical blood pressure management.")
                if highest_severity != "CRITICAL":
                    highest_severity = "HIGH"
                    dominant_category = "cardiovascular"
                    dominant_message = "⚠️ Hypertensive Urgency (BP > 180/120 mmHg). Urgent physician evaluation advised."

        # C. Severe Hyperpyrexia
        temp_c = measurements.get("temperature_c")
        temp_f = measurements.get("temperature_f")
        if (temp_c and temp_c >= 40.5) or (temp_f and temp_f >= 105.0):
            temp_str = f"{temp_c}°C" if temp_c else f"{temp_f}°F"
            triggers_found.append(f"Hyperpyrexia (Temperature: {temp_str})")
            evidence_found.append(f"Body temperature ({temp_str}) exceeds critical hyperpyrexic threshold (>=105°F / 40.5°C).")
            if highest_severity != "CRITICAL":
                highest_severity = "HIGH"
                dominant_category = "fever_emergency"
                dominant_message = "🚨 Severe Hyperpyrexia (>105°F / 40.5°C). Immediate medical antipyretic management and cooling required."

        # ── 2. Intake Question Answers Screening ──────────────────────────────
        for q_id, ans in intake_answers.items():
            ans_str = str(ans).strip().lower()
            if q_id in ("chest_radiation_redflag", "chest_radiation") and any(w in ans_str for w in ["yes", "true", "emergency"]):
                triggers_found.append("Chest pain radiating with autonomic symptoms (Confirmed in Clinical Inquiry)")
                evidence_found.append("Patient confirmed radiation of chest pain to arm/jaw/neck or associated sweating/dizziness during clinical intake.")
                highest_severity = "CRITICAL"
                dominant_category = "cardiac"
                dominant_message = self.RED_FLAG_PATTERNS["cardiac"]["message"]

            if q_id in ("headache_thunderclap_redflag", "thunderclap") and any(w in ans_str for w in ["yes", "true", "emergency"]):
                triggers_found.append("Thunderclap onset headache (Confirmed in Clinical Inquiry)")
                evidence_found.append("Patient confirmed headache struck at maximum intensity in seconds ('worst headache of life').")
                highest_severity = "CRITICAL"
                dominant_category = "neurological"
                dominant_message = self.RED_FLAG_PATTERNS["neurological"]["message"]

            if q_id in ("abd_blood_redflag", "gi_bleeding") and any(w in ans_str for w in ["yes", "true", "emergency"]):
                triggers_found.append("Gastrointestinal hemorrhage (Confirmed in Clinical Inquiry)")
                evidence_found.append("Patient confirmed presence of black tarry stool or blood in vomit during clinical intake.")
                highest_severity = "CRITICAL"
                dominant_category = "hemorrhagic"
                dominant_message = self.RED_FLAG_PATTERNS["hemorrhagic_dengue"]["message"]

            if q_id in ("skin_anaphylaxis_redflag", "anaphylaxis") and any(w in ans_str for w in ["yes", "true", "emergency"]):
                triggers_found.append("Anaphylactic airway swelling (Confirmed in Clinical Inquiry)")
                evidence_found.append("Patient confirmed rapid lip/tongue swelling or breathing difficulty following trigger.")
                highest_severity = "CRITICAL"
                dominant_category = "anaphylaxis"
                dominant_message = self.RED_FLAG_PATTERNS["anaphylaxis"]["message"]

            if q_id == "fever_dengue_signs" and "yes" in ans_str:
                triggers_found.append("Dengue warning signs with spontaneous bleeding (Confirmed in Clinical Inquiry)")
                evidence_found.append("Patient confirmed mucosal bleeding, petechiae, or extreme abdominal pain with fever.")
                if highest_severity != "CRITICAL":
                    highest_severity = "HIGH"
                    dominant_category = "hemorrhagic"
                    dominant_message = self.RED_FLAG_PATTERNS["hemorrhagic_dengue"]["message"]

        # ── 3. Multi-Domain Text & Symptom Keyword Screening ──────────────────
        combined_text = f"{raw_text} {' '.join(str(k) for k, v in structured_symptoms.items() if v is True)}"
        for domain_name, data in self.RED_FLAG_PATTERNS.items():
            for kw in data["keywords"]:
                if kw in combined_text:
                    if kw not in triggers_found:
                        triggers_found.append(kw)
                        evidence_found.append(f"Reported red flag clinical presentation: '{kw}'.")
                    if data["severity"] == "CRITICAL":
                        highest_severity = "CRITICAL"
                        dominant_category = data["category"]
                        dominant_message = data["message"]
                    elif highest_severity != "CRITICAL":
                        highest_severity = data["severity"]
                        dominant_category = data["category"]
                        dominant_message = data["message"]

        is_detected = len(triggers_found) > 0

        action_required = "ROUTINE"
        if highest_severity == "CRITICAL":
            action_required = "EMERGENCY_ESCALATION"
        elif highest_severity == "HIGH":
            action_required = "URGENT_EVALUATION"

        return {
            "red_flag_detected": is_detected,
            "severity": highest_severity,
            "triggers": triggers_found,
            "evidence": evidence_found,
            "category": dominant_category,
            "emergency_message": dominant_message or ("⚠️ Emergency red flags identified. Immediate clinical evaluation required." if is_detected else ""),
            "action_required": action_required
        }
