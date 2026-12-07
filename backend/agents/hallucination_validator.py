"""
HallucinationValidator — Phase 4 Deterministic Fact Grounding & Anti-Fabrication Engine.

Validates that:
1. Proposed diagnosis exists within the verified clinical differential pool.
2. Clinical evidence and reasoning are strictly grounded in patient-reported findings, vitals, or confirmed history.
3. No hallucinated symptoms, fabricated imaging/lab findings, or contradictory facts are introduced.
4. If a proposed diagnosis is medically unsupported or completely contradicted by explicit denials,
   it returns UNSUPPORTED_DIAGNOSIS.
"""

from typing import Dict, Any, List, Optional, Set
import re


class HallucinationValidator:
    """Deterministic clinical grounding & anti-hallucination validator."""

    # Common cardinal symptom expectations per condition for baseline grounding check
    CONDITION_CARDINAL_REQUIREMENTS = {
        "Common Cold": {"runny_nose", "sneezing", "sore_throat", "cough", "congestion"},
        "Acute Upper Respiratory Infection": {"cough", "runny_nose", "sore_throat", "congestion"},
        "Migraine": {"headache", "head_pain", "migraine"},
        "Tension Headache": {"headache", "head_pain"},
        "Sinus Headache": {"headache", "facial_pressure", "congestion"},
        "Cluster Headache": {"headache", "retro_orbital_pain", "eye_pain"},
        "UTI": {"dysuria", "urinary_frequency", "burning_urination", "urinary_urgency"},
        "Pneumonia": {"cough", "chest_pain", "breathing_difficulty", "fever"},
        "Asthma": {"wheezing", "breathing_difficulty", "cough", "chest_tightness"},
        "Bronchitis": {"cough", "chest_congestion", "sputum"},
        "Costochondritis": {"chest_pain", "rib_pain", "chest_tenderness"},
        "Gastritis": {"stomach_pain", "abdominal_pain", "heartburn", "acidity", "nausea"},
        "Acid Reflux": {"heartburn", "acid_reflux", "regurgitation", "chest_burning", "stomach_pain"},
        "Gastroenteritis": {"diarrhea", "vomiting", "nausea", "stomach_pain", "loose_stool"},
        "Dengue Fever": {"fever", "body_pain", "joint_pain", "rash", "retro_orbital_pain", "headache"},
        "Malaria": {"fever", "chills", "sweating", "shivering"},
        "Typhoid Fever": {"fever", "abdominal_pain", "headache", "fatigue"},
        "Vertigo": {"dizziness", "spinning", "loss_of_balance", "vertigo"},
        "Osteoarthritis": {"joint_pain", "joint_stiffness", "knee_pain"},
        "Sciatica": {"back_pain", "leg_pain", "shooting_pain", "sciatica", "numbness"},
        "Muscle Strain": {"body_pain", "muscle_cramps", "back_pain", "leg_pain", "stiffness"},
        "Hypertension": {"elevated_blood_pressure", "headache", "dizziness"},
        "Diabetes Type 2": {"excessive_thirst", "frequent_urination", "polydipsia", "fatigue", "elevated_glucose"},
        "Anemia": {"fatigue", "weakness", "dizziness", "pallor"},
        "Hypothyroidism": {"fatigue", "weight_gain", "cold_intolerance", "constipation"},
        "Conjunctivitis": {"eye_redness", "eye_discharge", "eye_itching", "eye_pain"},
        "Eye Strain": {"eye_pain", "dry_eyes", "headache"},
        "Ear Infection": {"ear_pain", "ear_fullness", "ear_discharge"},
        "Toothache / Dental Pulpitis": {"toothache", "tooth_pain", "jaw_pain", "mouth_ulcers"},
        "Temporomandibular Joint (TMJ) Dysfunction": {"jaw_pain", "jaw_clicking", "headache"},
        "Trigeminal Neuralgia": {"facial_pain", "electric_shock_pain", "headache"},
        "Shin Splints": {"shin_pain", "leg_pain", "body_pain"},
        "Calf Muscle Cramp": {"calf_pain", "muscle_cramps", "leg_pain"},
        "Achilles Tendinitis": {"heel_pain", "ankle_pain", "leg_pain"},
        "Rotator Cuff Tendinitis": {"shoulder_pain", "joint_pain", "body_pain"},
        "Tennis Elbow": {"elbow_pain", "joint_pain", "body_pain"},
        "De Quervain Tenosynovitis": {"wrist_pain", "joint_pain"},
        "Dysmenorrhea": {"menstrual_cramps", "abdominal_pain", "pelvic_pain"},
        "Peripheral Neuropathy": {"foot_pain", "neuropathic_pain", "burning", "tingling_numbness"},
        "Fibromyalgia": {"widespread_pain", "body_pain", "fatigue"},
        "Superficial Thermal Burn": {"burn_injury", "thermal_burn", "scald", "skin_pain", "blister", "arm_hand"}
    }

    FABRICATED_LAB_PATTERNS = [
        r"x-ray\s+revealed\s+consolidation",
        r"blood\s+culture\s+positive\s+for",
        r"ct\s+scan\s+showed\s+infarction",
        r"biopsy\s+confirmed\s+malignancy",
        r"mri\s+demonstrated\s+herniation",
        r"lumbar\s+puncture\s+showed\s+pleocytosis"
    ]

    def validate(
        self,
        proposed_disease: str,
        differential_diagnoses: List[Dict[str, Any]],
        cpr: Any,  # ClinicalProblemRepresentation or Dict
        raw_text: str = "",
        reasoning_trace: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Validates clinical grounding, absence of fabrication, and evidentiary support.
        """
        issues: List[str] = []
        is_supported = True
        hallucination_detected = False
        norm_proposed = str(proposed_disease or "").lower().strip()

        if not proposed_disease or proposed_disease in ("Unknown", "Insufficient Information"):
            return {
                "is_grounded": True,
                "hallucination_detected": False,
                "issues": [],
                "unsupported_reasons": [],
                "is_in_differential": True
            }

        # ── 1. Check if Proposed Disease is in Differential ────────────────────
        diff_conditions = set()
        for d in differential_diagnoses:
            c_name = d.get("condition") or d.get("disease") or ""
            if c_name:
                diff_conditions.add(c_name.lower().strip())

        def _clean_name(name_str):
            return re.sub(r"[^a-z0-9]", " ", str(name_str).lower()).replace("type", "").replace("acute", "").replace("chronic", "").replace("mild", "").strip()

        clean_proposed = _clean_name(proposed_disease)
        in_diff = any(
            clean_proposed in _clean_name(c) or _clean_name(c) in clean_proposed or any(w in _clean_name(c) for w in clean_proposed.split() if len(w) >= 4)
            for c in diff_conditions
        ) if diff_conditions else True

        if not in_diff and len(diff_conditions) > 0:
            issues.append(f"Proposed diagnosis '{proposed_disease}' is not present in the evidence-ranked differential pool.")
            is_supported = False

        # ── 2. Extract Patient Positive & Negative Findings ────────────────────
        positive_keys: Set[str] = set()
        negative_keys: Set[str] = set()
        raw_lower = (raw_text or "").lower()

        if hasattr(cpr, "positive_findings"):
            for f in cpr.positive_findings:
                positive_keys.add(f.finding.lower())
        elif isinstance(cpr, dict):
            for k, v in cpr.get("positive_findings", {}).items() if isinstance(cpr.get("positive_findings"), dict) else []:
                if v: positive_keys.add(k.lower())
            for k in cpr.get("positive_symptoms", []):
                positive_keys.add(str(k).lower())

        if hasattr(cpr, "negative_findings"):
            for f in cpr.negative_findings:
                negative_keys.add(f.finding.lower())
        elif isinstance(cpr, dict):
            for k in cpr.get("negative_symptoms", []):
                negative_keys.add(str(k).lower())

        # Also search raw text tokens
        for sym_tok in ["cough", "fever", "headache", "dysuria", "chest_pain", "rash", "vomiting", "diarrhea", "dizziness"]:
            if sym_tok.replace("_", " ") in raw_lower or sym_tok in raw_lower:
                positive_keys.add(sym_tok)

        # ── 3. Check for Cardinal Grounding Support ────────────────────────────
        cardinal_reqs = self.CONDITION_CARDINAL_REQUIREMENTS.get(proposed_disease)
        if not cardinal_reqs:
            for c_key, reqs in self.CONDITION_CARDINAL_REQUIREMENTS.items():
                if c_key.lower() in norm_proposed or norm_proposed in c_key.lower():
                    cardinal_reqs = reqs
                    break

        if cardinal_reqs:
            # Check if at least one cardinal symptom was reported or matches raw text
            has_any_cardinal = any(
                req in positive_keys or req.replace("_", " ") in raw_lower
                for req in cardinal_reqs
            )
            # Check if ALL cardinal symptoms were explicitly denied by the patient
            all_denied = any(
                req in negative_keys for req in cardinal_reqs
            ) and not has_any_cardinal

            if all_denied:
                issues.append(f"Diagnosis '{proposed_disease}' directly contradicts patient's explicit denials of its cardinal findings ({', '.join(cardinal_reqs)}).")
                is_supported = False
            elif not has_any_cardinal and len(positive_keys) > 0:
                issues.append(f"Diagnosis '{proposed_disease}' lacks evidentiary grounding in any of its cardinal clinical presentations ({', '.join(cardinal_reqs)}).")
                is_supported = False

        # ── 4. Detect Fabricated Lab / Imaging Assertions in Reasoning ─────────
        reasoning_str = " ".join(reasoning_trace or []).lower()
        for lab_pat in self.FABRICATED_LAB_PATTERNS:
            if re.search(lab_pat, reasoning_str):
                # Verify if patient actually reported this in raw text
                if not any(w in raw_lower for w in ["x-ray", "blood culture", "ct scan", "mri", "biopsy", "lab test", "doctor confirmed"]):
                    issues.append(f"Fabricated objective diagnostic test result detected in reasoning: '{lab_pat}'.")
                    hallucination_detected = True
                    is_supported = False

        return {
            "is_grounded": is_supported and not hallucination_detected,
            "hallucination_detected": hallucination_detected,
            "issues": issues,
            "unsupported_reasons": issues,
            "is_in_differential": in_diff
        }
