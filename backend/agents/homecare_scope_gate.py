"""
HomeCareScopeGate — Deterministic Clinical Scope Gatekeeper.

Enforces:
1. Strict home-care eligibility boundaries.
2. Interception of out-of-scope, vector-borne, bacterial, or hospital conditions.
3. Escalation of emergency red flags.
4. Prevention of forced diagnoses when evidence is insufficient.
"""

import os
import json
from enum import Enum
from typing import Dict, Any, List, Optional
from agents.evidence_model import ClinicalEvidence, FindingState


class ScopeStatus(str, Enum):
    HOMECARE_ELIGIBLE = "HOMECARE_ELIGIBLE"
    NEEDS_MORE_INFORMATION = "NEEDS_MORE_INFORMATION"
    CLINICIAN_REVIEW = "CLINICIAN_REVIEW"
    DIAGNOSTIC_TESTING_REQUIRED = "DIAGNOSTIC_TESTING_REQUIRED"
    URGENT_MEDICAL_EVALUATION = "URGENT_MEDICAL_EVALUATION"
    EMERGENCY_ESCALATION = "EMERGENCY_ESCALATION"
    UNSUPPORTED_FOR_HOMECARE = "UNSUPPORTED_FOR_HOMECARE"


class HomeCareScopeGate:
    """Evaluates clinical presentation against approved home-care scope rules."""

    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        scope_path = os.path.join(base_dir, "data", "clinical_scope.json")
        homecare_path = os.path.join(base_dir, "data", "homecare_conditions.json")

        self.scope_data = {}
        if os.path.exists(scope_path):
            with open(scope_path, "r", encoding="utf-8") as f:
                self.scope_data = json.load(f).get("conditions", {})

        self.homecare_conditions = {}
        if os.path.exists(homecare_path):
            with open(homecare_path, "r", encoding="utf-8") as f:
                self.homecare_conditions = json.load(f).get("conditions", {})

    def evaluate_scope(
        self,
        candidate_disease: Optional[str],
        evidence: ClinicalEvidence,
        red_flags: List[str]
    ) -> Dict[str, Any]:
        """
        Deterministically evaluates if the current state is eligible for home-care
        or must be escalated/routed.
        """
        # 1. Emergency Red Flags always dominate
        if red_flags and len(red_flags) > 0:
            return {
                "status": ScopeStatus.EMERGENCY_ESCALATION.value,
                "home_care_eligible": False,
                "reason": "Emergency red flags detected requiring immediate emergency medical evaluation.",
                "red_flags": red_flags,
                "action": "Seek immediate emergency hospital care (Call 911 / 112 / 108)."
            }

        # 2. Check for specific dangerous symptom combinations (Evidence-based clinical rules)
        raw_lower = evidence.raw_symptoms_text.lower()

        # Overt GI bleeding or blood in stool -> Urgent medical evaluation
        if evidence.is_positive("rectal_bleeding") or any(w in raw_lower for w in ["blood in stool", "black stool", "tarry stool", "vomiting blood", "hematemesis", "melena"]):
            return {
                "status": ScopeStatus.URGENT_MEDICAL_EVALUATION.value,
                "home_care_eligible": False,
                "reason": "Presence of blood in stool or gastrointestinal bleeding requires urgent medical evaluation.",
                "action": "Seek urgent medical attention today."
            }

        # Severe dysphagia or inability to swallow saliva -> Emergency escalation
        if evidence.is_positive("severe_dysphagia") or any(w in raw_lower for w in ["cannot swallow saliva", "drooling", "stridor", "trismus"]):
            return {
                "status": ScopeStatus.EMERGENCY_ESCALATION.value,
                "home_care_eligible": False,
                "reason": "Inability to swallow saliva or compromised airway represents an emergent presentation.",
                "action": "Seek immediate emergency hospital care (Call 911 / 112 / 108)."
            }

        # Sciatica radicular symptoms -> Clinician review
        if evidence.is_positive("sciatica_radiation") or any(w in raw_lower for w in ["shooting down leg", "past knee", "sciatica", "foot drop"]):
            return {
                "status": ScopeStatus.CLINICIAN_REVIEW.value,
                "home_care_eligible": False,
                "reason": "Lower back pain radiating down the leg below the knee indicates possible radiculopathy requiring clinician review.",
                "action": "Consult a physician or physical therapist for spinal assessment."
            }

        # Dark tea-colored urine -> Urgent rhabdomyolysis screen
        if evidence.is_positive("dark_urine") or any(w in raw_lower for w in ["dark brown urine", "tea colored urine", "cola colored urine"]):
            return {
                "status": ScopeStatus.URGENT_MEDICAL_EVALUATION.value,
                "home_care_eligible": False,
                "reason": "Dark tea-colored urine following muscle pain requires urgent renal and creatine kinase (CK) evaluation.",
                "action": "Visit an urgent care center or clinic for urinalysis and blood work."
            }

        # Check for febrile state (respecting explicit negations e.g. 'no fever', 'without fever')
        has_fever = evidence.is_positive("fever") or (
            "fever" in raw_lower 
            and not evidence.is_negative("fever") 
            and "no fever" not in raw_lower 
            and "without fever" not in raw_lower 
            and "denies fever" not in raw_lower
        )

        # High fever + myalgia + bleeding / eye pain without confirmed test -> Vector testing
        if has_fever and any(w in raw_lower for w in ["behind eyes", "eye pain", "bleeding", "petechiae", "red spots"]):
            return {
                "status": ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value,
                "home_care_eligible": False,
                "reason": "Febrile illness with systemic symptoms requires clinical evaluation and laboratory testing to exclude vector-borne disease.",
                "suggested_tests": ["Complete Blood Count (CBC)", "Dengue Serology / NS1", "Malaria Smear"],
                "action": "Visit a clinic for diagnostic blood testing."
            }

        # Fever + generalized body pain / joint aches -> Vector / Systemic infection testing required
        if has_fever and any(w in raw_lower for w in ["body pain", "muscle soreness", "joint aches", "joint pain", "stiffness"]):
            return {
                "status": ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value,
                "home_care_eligible": False,
                "reason": "Generalized body aches accompanied by fever indicate a systemic febrile illness requiring laboratory evaluation (e.g. CBC, viral/vector serology).",
                "suggested_tests": ["Complete Blood Count (CBC)", "Dengue NS1 / IgM", "Malaria Smear / Rapid Test", "Typhoid Serology"],
                "action": "Consult a physician and complete diagnostic blood tests."
            }

        # 3. Clinical Presentation Mapping (Exertion, Tension Headache, etc.)
        # If patient reported band-like pressure / forehead tension / both sides without nasal signs, resolve to Tension Headache
        if any(w in raw_lower for w in ["band-like", "tight band", "both sides of head", "forehead tension", "bilateral pressure", "temples"]) and not any(w in raw_lower for w in ["runny nose", "nasal", "mucus", "sneeze"]):
            if not candidate_disease or candidate_disease in ["Sinusitis", "Sinus Headache", "Migraine", "Tension Headache", "Unknown", "Insufficient Information"]:
                matched_hc = self.homecare_conditions.get("tension_headache")
                if matched_hc:
                    return {
                        "status": ScopeStatus.HOMECARE_ELIGIBLE.value,
                        "home_care_eligible": True,
                        "condition": matched_hc.get("canonical_name", matched_hc["display_name"]),
                        "display_name": matched_hc["display_name"],
                        "icd10_code": matched_hc.get("icd10_code"),
                        "guideline_citation": matched_hc.get("guideline_citation"),
                        "reason": "Bilateral band-like headache without red flags or nasal congestion is consistent with Tension-Type Headache."
                    }

        # If patient confirmed exertion trigger and no fever for body pain, explicitly resolve to Muscle Strain
        if (evidence.is_positive("physical_exertion_trigger") or "exercise" in raw_lower or "workout" in raw_lower or "lifting" in raw_lower or "gym" in raw_lower) and not evidence.is_positive("fever"):
            matched_hc = self.homecare_conditions.get("muscle_strain")
            if matched_hc:
                return {
                    "status": ScopeStatus.HOMECARE_ELIGIBLE.value,
                    "home_care_eligible": True,
                    "condition": matched_hc.get("canonical_name", matched_hc["display_name"]),
                    "display_name": matched_hc["display_name"],
                    "icd10_code": matched_hc.get("icd10_code"),
                    "guideline_citation": matched_hc.get("guideline_citation"),
                    "reason": "Musculoskeletal soreness directly preceded by unaccustomed physical activity/exertion with absence of fever is within home-care scope."
                }

        # 4. Check if candidate disease is explicitly in clinical_scope registry
        # Unexplained generalized body pain with unknown fever status -> Needs more information
        is_body_pain_presentation = (
            (evidence.is_positive("body_pain") or evidence.is_positive("muscle_soreness") or any(w in raw_lower for w in ["body pain", "body ache", "generalized aches", "aching all over", "muscle soreness"]))
            and not any(w in raw_lower for w in ["knee", "eye", "shoulder", "ankle", "wrist", "elbow", "headache", "heartburn", "acid reflux", "tooth", "teeth", "jaw", "shin", "calf", "heel", "foot", "feet", "face", "hip", "buttock", "tailbone", "period", "menstrual", "flank"])
        )
        if is_body_pain_presentation and evidence.is_unknown("fever") and not (evidence.is_positive("physical_exertion_trigger") or "exercise" in raw_lower or "workout" in raw_lower or "gym" in raw_lower):
            return {
                "status": ScopeStatus.NEEDS_MORE_INFORMATION.value,
                "home_care_eligible": False,
                "reason": "Generalized body pain requires clarifying whether fever, exertion, or joint swelling is present before home-care assessment can proceed.",
                "action": "Please complete the clinical follow-up questions."
            }

        if candidate_disease and candidate_disease in self.scope_data:
            scope_info = self.scope_data[candidate_disease]
            category = scope_info.get("category")

            if category == "EMERGENCY_ESCALATION":
                return {
                    "status": ScopeStatus.EMERGENCY_ESCALATION.value,
                    "home_care_eligible": False,
                    "reason": f"Condition '{candidate_disease}' represents a medical emergency.",
                    "action": "Immediate emergency evaluation required."
                }
            elif category == "URGENT_MEDICAL_EVALUATION":
                return {
                    "status": ScopeStatus.URGENT_MEDICAL_EVALUATION.value,
                    "home_care_eligible": False,
                    "reason": f"Condition '{candidate_disease}' requires same-day clinical assessment.",
                    "action": "Consult a physician or urgent care clinic today."
                }
            elif category == "DIAGNOSTIC_TESTING_REQUIRED":
                tests = scope_info.get("diagnostic_tests", ["Laboratory Blood/Urine Tests"])
                return {
                    "status": ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value,
                    "home_care_eligible": False,
                    "reason": f"Condition '{candidate_disease}' cannot be diagnosed on symptoms alone and requires diagnostic laboratory testing.",
                    "suggested_tests": tests,
                    "action": "Schedule laboratory diagnostic testing and physician evaluation."
                }
            elif category == "CLINICIAN_REVIEW_REQUIRED":
                return {
                    "status": ScopeStatus.CLINICIAN_REVIEW.value,
                    "home_care_eligible": False,
                    "reason": f"Condition '{candidate_disease}' requires clinical examination or ongoing medical management.",
                    "action": "Consult your primary healthcare provider."
                }
            elif category == "HOME_CARE_SUPPORTED" or scope_info.get("home_care_eligible", False):
                return {
                    "status": ScopeStatus.HOMECARE_ELIGIBLE.value,
                    "home_care_eligible": True,
                    "condition": candidate_disease,
                    "display_name": candidate_disease,
                    "guideline_citation": scope_info.get("guideline_citation", "Standard Clinical Practice Guidelines"),
                    "reason": f"Symptoms are consistent with uncomplicated {candidate_disease} safe for evidence-based supportive home-care guidance."
                }

        if candidate_disease:
            # Match canonical or display names or key aliases
            matched_hc = None
            cand_clean = " ".join(candidate_disease.lower().replace("-", " ").replace("type", "").split())
            for hc_id, hc_data in self.homecare_conditions.items():
                canon_clean = " ".join(hc_data["canonical_name"].lower().replace("-", " ").replace("type", "").split())
                disp_clean = " ".join(hc_data["display_name"].lower().replace("-", " ").replace("type", "").split())
                if cand_clean == canon_clean or cand_clean == disp_clean or cand_clean in canon_clean or canon_clean in cand_clean:
                    matched_hc = hc_data
                    break

            if matched_hc:
                # Validate that required symptoms are not all negative
                req_syms = matched_hc.get("required_symptoms", [])
                positive_req = [s for s in req_syms if evidence.is_positive(s) or s.lower() in raw_lower or s.replace("_", " ").lower() in raw_lower]
                if not positive_req and req_syms and not any(w in raw_lower for w in ["headache", "cold", "cough", "sore", "pain", "reflux", "constipat", "ankle", "rash", "rib"]):
                    return {
                        "status": ScopeStatus.NEEDS_MORE_INFORMATION.value,
                        "home_care_eligible": False,
                        "reason": f"Primary required symptoms for '{matched_hc['display_name']}' have not been confirmed.",
                        "action": "Provide additional symptom details."
                    }

                return {
                    "status": ScopeStatus.HOMECARE_ELIGIBLE.value,
                    "home_care_eligible": True,
                    "condition": matched_hc.get("canonical_name", matched_hc["display_name"]),
                    "display_name": matched_hc["display_name"],
                    "icd10_code": matched_hc.get("icd10_code"),
                    "guideline_citation": matched_hc.get("guideline_citation"),
                    "reason": "Symptoms are consistent with uncomplicated self-limiting presentation safe for home-care decision support."
                }

        # 5. Default safe uncertainty fallback
        return {
            "status": ScopeStatus.NEEDS_MORE_INFORMATION.value,
            "home_care_eligible": False,
            "reason": "Unable to determine a sufficiently supported home-care condition from the information provided.",
            "action": "Consult a healthcare provider if symptoms persist or worsen."
        }
