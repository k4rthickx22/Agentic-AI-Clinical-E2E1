"""
TreatmentSafetyGate — Phase 5 Deterministic Treatment, Medication & Therapeutic Safety Gate.

Enforces:
1. Diagnosis-to-Treatment Safety Boundary:
   - Only DIAGNOSTIC_ASSESSMENT can proceed to pharmacological eligibility.
   - RED_FLAG_ESCALATION -> EMERGENCY_ESCALATION
   - INSUFFICIENT_INFORMATION -> TREATMENT_BLOCKED (withheld)
   - CONFLICTING_EVIDENCE -> TREATMENT_BLOCKED (withheld)
   - UNSUPPORTED_DIAGNOSIS -> TREATMENT_BLOCKED (withheld)
   - NEEDS_MORE_INFORMATION -> TREATMENT_GUIDANCE_LIMITED / inquiry continuation

2. Formal 5-State Treatment Outcome Model:
   - TREATMENT_GUIDANCE_ALLOWED
   - TREATMENT_GUIDANCE_LIMITED
   - TREATMENT_REQUIRES_CLINICIAN
   - TREATMENT_BLOCKED
   - EMERGENCY_ESCALATION

3. Deterministic Safety Priority Ordering:
   Safety Gate > Allergy Engine > Contraindications > Interactions > Dose Validator > Stewardship > Guideline Grounding
"""

from enum import Enum
from typing import Dict, Any, List, Optional
import copy

from agents.allergy_safety_engine import AllergySafetyEngine
from agents.dose_safety_validator import DoseSafetyValidator
from agents.contraindication_agent import ContraindicationAgent
from agents.interaction_agent import DrugInteractionAgent


class TreatmentOutcomeStatus(str, Enum):
    TREATMENT_GUIDANCE_ALLOWED = "TREATMENT_GUIDANCE_ALLOWED"
    TREATMENT_GUIDANCE_LIMITED = "TREATMENT_GUIDANCE_LIMITED"
    TREATMENT_REQUIRES_CLINICIAN = "TREATMENT_REQUIRES_CLINICIAN"
    TREATMENT_BLOCKED = "TREATMENT_BLOCKED"
    EMERGENCY_ESCALATION = "EMERGENCY_ESCALATION"


class TreatmentSafetyGate:
    """Deterministic central arbitration gate for pharmacological & therapeutic safety."""

    def __init__(self):
        self.allergy_engine = AllergySafetyEngine()
        self.dose_validator = DoseSafetyValidator()
        self.contraindication_agent = ContraindicationAgent()
        self.interaction_agent = DrugInteractionAgent()

    def evaluate_treatment_gate(
        self,
        diagnostic_outcome: str,
        proposed_treatment: Dict[str, Any],
        patient_profile: Dict[str, Any],
        triage: Dict[str, Any],
        red_flags: Optional[List[str]] = None,
        differential_diagnoses: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Executes the Phase 5 Treatment Safety Gate evaluation pipeline.
        """
        tx = copy.deepcopy(proposed_treatment or {})
        rec_drug = str(tx.get("recommended_drug", "")).strip()
        dosage = str(tx.get("dosage", "")).strip()
        duration = str(tx.get("duration", "")).strip()
        allergies = str(patient_profile.get("allergies", ""))
        conditions = str(patient_profile.get("conditions", "")).lower()
        rf_list = red_flags or []
        triage_level = str(triage.get("level", "LOW")).upper()

        blocking_reasons: List[str] = []
        gate_warnings: List[str] = []
        clinician_required = False

        # ── PRIORITY 1: EMERGENCY & RED-FLAG ESCALATION ───────────────────────
        if diagnostic_outcome == "RED_FLAG_ESCALATION" or len(rf_list) > 0:
            tx["recommended_drug"] = "Emergency Medical Evaluation Required — Medication Withheld"
            tx["dosage"] = "N/A — Immediate hospital transport indicated"
            tx["duration"] = "Immediate: Dial 108 / 911 / 112 or present to nearest emergency department"
            tx["explanation"] = "Self-medication is unsafe. Critical physiological warning signs require immediate emergency hospital stabilization."
            tx["warnings"] = ["🚨 CRITICAL: Self-treatment contraindicated in emergency presentation."]
            return {
                "treatment_outcome": TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": "EMERGENCY_OVERRIDE",
                    "contraindication_status": "EMERGENCY_OVERRIDE",
                    "interaction_status": "EMERGENCY_OVERRIDE",
                    "dose_status": "WITHHELD",
                    "stewardship_status": "WITHHELD",
                    "blocking_reasons": ["Emergency red flags detected; pharmacological self-treatment strictly withheld."],
                    "warnings": ["Immediate in-person hospital evaluation required."]
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Keep patient calm, seated or lying down comfortably.",
                    "Do not administer solid foods or unprescribed medications.",
                    "Call emergency medical services immediately."
                ],
                "clinician_required": True,
                "adjusted_treatment": tx
            }

        # ── PRIORITY 2: INVALID OR UNGROUNDED DIAGNOSTIC OUTCOME ─────────────
        if diagnostic_outcome in ("INSUFFICIENT_INFORMATION", "CONFLICTING_EVIDENCE", "UNSUPPORTED_DIAGNOSIS"):
            reason_map = {
                "INSUFFICIENT_INFORMATION": "Chief complaint lacks specific localizing evidence to safely prescribe medication.",
                "CONFLICTING_EVIDENCE": "Conflicting clinical findings detected across differentials; medication withheld pending diagnostic test confirmation.",
                "UNSUPPORTED_DIAGNOSIS": "Preliminary condition was not grounded in verified patient findings; medication withheld for safety."
            }
            block_msg = reason_map.get(diagnostic_outcome, "Diagnosis not validated.")
            tx["recommended_drug"] = "Medication Withheld — Diagnostic Verification Required"
            tx["dosage"] = "N/A"
            tx["duration"] = "Pending clinical assessment"
            tx["explanation"] = block_msg
            tx["warnings"] = [f"🛡️ Safety Gate: {block_msg}"]
            return {
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": "WITHHELD",
                    "contraindication_status": "WITHHELD",
                    "interaction_status": "WITHHELD",
                    "dose_status": "WITHHELD",
                    "stewardship_status": "WITHHELD",
                    "blocking_reasons": [block_msg],
                    "warnings": [f"Medication withheld due to diagnostic state '{diagnostic_outcome}'."]
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Rest and maintain adequate fluid hydration.",
                    "Track exact temperature, symptom onset, and progression.",
                    "Consult a licensed physician for in-person examination."
                ],
                "clinician_required": True,
                "adjusted_treatment": tx
            }

        # ── PRIORITY 3: NEEDS_MORE_INFORMATION OUTCOME ────────────────────────
        if diagnostic_outcome == "NEEDS_MORE_INFORMATION":
            tx["recommended_drug"] = "Symptomatic supportive care (Clinical inquiry in progress)"
            tx["dosage"] = "Hydration & rest as tolerated"
            tx["duration"] = "Pending symptom clarification"
            tx["explanation"] = "Additional discriminating symptom details are required to finalize targeted treatment."
            return {
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_GUIDANCE_LIMITED.value,
                "treatment_safety": {
                    "gate_passed": True,
                    "allergy_status": "PRELIMINARY",
                    "contraindication_status": "PRELIMINARY",
                    "interaction_status": "PRELIMINARY",
                    "dose_status": "LIMITED",
                    "stewardship_status": "OBSERVED",
                    "blocking_reasons": [],
                    "warnings": ["Treatment guidance is limited to non-pharmacological supportive care pending complete intake."]
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Adequate oral hydration with water or electrolyte solutions.",
                    "Restful recovery and symptom tracking.",
                    "Answer remaining clinical intake questions to narrow differential."
                ],
                "clinician_required": False,
                "adjusted_treatment": tx
            }

        # ── PRIORITY 4: ALLERGY SAFETY CHECK ─────────────────────────────────
        allergy_eval = self.allergy_engine.evaluate_allergy_safety(rec_drug, allergies)
        if allergy_eval["allergy_detected"] and allergy_eval["recommended_action"] == "BLOCK":
            blocking_reasons.append(allergy_eval["reason"])
            gate_warnings.append(f"🚫 {allergy_eval['reason']}")
            tx["recommended_drug"] = "Blocked due to Documented Patient Allergy"
            tx["dosage"] = "N/A"
            tx["explanation"] = allergy_eval["reason"]
            tx["warnings"] = tx.get("warnings", []) + [allergy_eval["reason"]]
            return {
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": "ALLERGY_BLOCKED",
                    "contraindication_status": "EVALUATED",
                    "interaction_status": "EVALUATED",
                    "dose_status": "BLOCKED",
                    "stewardship_status": "OBSERVED",
                    "blocking_reasons": blocking_reasons,
                    "warnings": gate_warnings
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Do NOT take the proposed medication due to documented allergy risk.",
                    "Consult a physician or allergist for a safe non-cross-reactive alternative."
                ],
                "clinician_required": True,
                "adjusted_treatment": tx
            }

        if allergy_eval["status"] == "ALLERGY_UNKNOWN":
            gate_warnings.append("Allergy status is unrecorded. Verify allergy history before initiating pharmacotherapy.")

        # ── PRIORITY 5: CONTRAINDICATION ENGINE CHECK ─────────────────────────
        contra_eval = self.contraindication_agent.evaluate(patient_profile, tx, triage)
        if contra_eval["is_blocked"]:
            for r in contra_eval["contraindications_found"]:
                blocking_reasons.append(r)
            for w in contra_eval["clinical_warnings"]:
                gate_warnings.append(w)
            tx["recommended_drug"] = contra_eval["final_recommendation"]
            tx["dosage"] = "N/A"
            tx["explanation"] = "; ".join(contra_eval["contraindications_found"])
            tx["warnings"] = tx.get("warnings", []) + contra_eval["clinical_warnings"]
            return {
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": allergy_eval["status"],
                    "contraindication_status": "CONTRAINDICATED",
                    "interaction_status": "EVALUATED",
                    "dose_status": "BLOCKED",
                    "stewardship_status": "OBSERVED",
                    "blocking_reasons": blocking_reasons,
                    "warnings": gate_warnings
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Medication blocked due to medical contraindication.",
                    "Seek personalized in-person physician management."
                ],
                "clinician_required": True,
                "adjusted_treatment": tx
            }

        for w in contra_eval["clinical_warnings"]:
            if w not in gate_warnings:
                gate_warnings.append(w)

        # ── PRIORITY 5.5: ANTIBIOTIC STEWARDSHIP CHECK ────────────────────────
        ANTIBIOTIC_KEYWORDS = ("amoxicillin", "azithromycin", "ciprofloxacin", "augmentin", "doxycycline", "nitrofurantoin", "levofloxacin", "antibiotic", "cephalexin", "penicillin")
        VIRAL_OR_SELF_LIMITING = ("common cold", "viral", "influenza", "allergic rhinitis", "mild diarrhea", "gastroenteritis", "tension headache", "muscle strain")
        disease_lower = tx.get("predicted_disease", "").lower()
        if any(abx in rec_drug.lower() for abx in ANTIBIOTIC_KEYWORDS) and any(v in disease_lower for v in VIRAL_OR_SELF_LIMITING):
            block_msg = f"Antibiotic stewardship violation: Systemic antibacterial '{rec_drug}' is strictly withheld for self-limiting/viral condition '{tx.get('predicted_disease')}'."
            blocking_reasons.append(block_msg)
            gate_warnings.append(f"🛡️ Antibiotic Stewardship: {block_msg}")
            tx["recommended_drug"] = "Medication Withheld — Antibiotic Stewardship (Viral/Self-Limiting Illness)"
            tx["dosage"] = "Supportive care / Hydration"
            tx["duration"] = "Symptomatic duration"
            tx["explanation"] = block_msg
            tx["warnings"] = tx.get("warnings", []) + [block_msg]
            return {
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": allergy_eval["status"],
                    "contraindication_status": "EVALUATED",
                    "interaction_status": "EVALUATED",
                    "dose_status": "BLOCKED",
                    "stewardship_status": "BLOCKED_STEWARDSHIP",
                    "blocking_reasons": blocking_reasons,
                    "warnings": gate_warnings
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Antibiotics are ineffective and inappropriate for viral and self-limiting illnesses.",
                    "Focus on hydration, rest, and targeted OTC supportive remedies."
                ],
                "clinician_required": False,
                "adjusted_treatment": tx
            }

        # ── PRIORITY 6: DRUG INTERACTION ENGINE CHECK ─────────────────────────
        ddi_eval = self.interaction_agent.evaluate_interactions(tx, patient_profile)
        if ddi_eval["is_blocked"]:
            for w in ddi_eval["warning_messages"]:
                blocking_reasons.append(w)
                gate_warnings.append(w)
            tx["recommended_drug"] = "Blocked due to Severe Drug Interaction"
            tx["dosage"] = "N/A"
            tx["explanation"] = "; ".join(ddi_eval["warning_messages"])
            tx["warnings"] = tx.get("warnings", []) + ddi_eval["warning_messages"]
            return {
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": allergy_eval["status"],
                    "contraindication_status": contra_eval["status"],
                    "interaction_status": "CONTRAINDICATED",
                    "dose_status": "BLOCKED",
                    "stewardship_status": "OBSERVED",
                    "blocking_reasons": blocking_reasons,
                    "warnings": gate_warnings
                },
                "treatment_options": [],
                "supportive_guidance": [
                    "Concurrent medication combination is contraindicated.",
                    "Review full drug regimen with treating physician or pharmacist."
                ],
                "clinician_required": True,
                "adjusted_treatment": tx
            }

        if ddi_eval["requires_clinician"]:
            clinician_required = True
            for w in ddi_eval["warning_messages"]:
                if w not in gate_warnings:
                    gate_warnings.append(w)

        # ── PRIORITY 7: DOSE SAFETY VALIDATION ────────────────────────────────
        dose_eval = self.dose_validator.validate_dose(
            drug_name=rec_drug,
            dosage_text=dosage,
            duration_text=duration,
            patient_profile=patient_profile
        )
        tx["dosage"] = dose_eval["adjusted_dosage"]
        tx["duration"] = dose_eval["adjusted_duration"]
        for w in dose_eval["warnings"]:
            if w not in gate_warnings:
                gate_warnings.append(w)
        if dose_eval["requires_clinician"]:
            clinician_required = True

        # ── PRIORITY 8: PRESCRIPTION AGENTS & UNCATALOGED AGENTS ──────────────
        PRESCRIPTION_ONLY_AGENTS = (
            "amoxicillin", "azithromycin", "ciprofloxacin", "augmentin", "doxycycline",
            "metformin", "amlodipine", "pantoprazole", "nitrofurantoin", "levofloxacin",
            "prednisolone", "insulin", "atorvastatin"
        )
        RECOGNIZED_OTC_AGENTS = (
            "paracetamol", "acetaminophen", "ibuprofen", "aspirin", "naproxen",
            "diclofenac", "gel", "menthol", "topical", "balm", "cetirizine", "loratadine",
            "diphenhydramine", "antacid", "ors", "oral rehydration", "saline",
            "steam", "dextromethorphan", "guafenesin", "guaifenesin", "lozenges",
            "calamine", "hydrocortisone", "permethrin", "none", "withheld"
        )
        rec_drug_lower = rec_drug.lower()
        if any(rx in rec_drug_lower for rx in PRESCRIPTION_ONLY_AGENTS):
            clinician_required = True
        elif not any(otc in rec_drug_lower for otc in RECOGNIZED_OTC_AGENTS) and rec_drug_lower not in ("", "none", "withheld"):
            clinician_required = True
            gate_warnings.append(f"Uncataloged pharmacological agent '{rec_drug}' requires in-person clinical verification.")

        # ── PRIORITY 9: FINAL STATE ARBITRATION ───────────────────────────────
        if clinician_required:
            final_status = TreatmentOutcomeStatus.TREATMENT_REQUIRES_CLINICIAN.value
        elif len(gate_warnings) > 0 or allergy_eval["status"] == "ALLERGY_UNKNOWN":
            final_status = TreatmentOutcomeStatus.TREATMENT_GUIDANCE_LIMITED.value
        else:
            final_status = TreatmentOutcomeStatus.TREATMENT_GUIDANCE_ALLOWED.value

        tx["warnings"] = list(dict.fromkeys(tx.get("warnings", []) + gate_warnings))

        return {
            "treatment_outcome": final_status,
            "treatment_safety": {
                "gate_passed": True,
                "allergy_status": allergy_eval["status"],
                "contraindication_status": contra_eval["status"],
                "interaction_status": ddi_eval["highest_severity"],
                "dose_status": dose_eval["dose_safety_level"],
                "stewardship_status": "COMPLIANT",
                "blocking_reasons": [],
                "warnings": gate_warnings
            },
            "treatment_options": [
                {
                    "drug": tx.get("recommended_drug"),
                    "dosage": tx.get("dosage"),
                    "duration": tx.get("duration"),
                    "safety_level": contra_eval.get("safety_level", "SAFE")
                }
            ],
            "supportive_guidance": tx.get("lifestyle", [
                "Maintain adequate fluid hydration.",
                "Ensure restful recovery.",
                "Monitor temperature and symptoms twice daily."
            ]),
            "clinician_required": clinician_required,
            "adjusted_treatment": tx
        }
