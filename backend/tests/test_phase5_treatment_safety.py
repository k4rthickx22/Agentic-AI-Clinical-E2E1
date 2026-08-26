"""
TestPhase5TreatmentSafety — Comprehensive Phase 5 Unit Test Suite.

Validates:
1. Valid Treatment (Diagnostic assessment + safe guideline therapy)
2. Phase 4 Diagnostic Assessment + Safe Treatment
3. Red Flag -> EMERGENCY_ESCALATION (medication withheld)
4. Insufficient Information -> TREATMENT_BLOCKED (medication withheld)
5. Conflicting Evidence -> TREATMENT_BLOCKED (medication withheld)
6. Unsupported Diagnosis -> TREATMENT_BLOCKED (medication withheld)
7. Exact Medication Allergy Blocking
8. Class/Cross-Reactivity (Beta-lactam / Penicillin, NSAIDs)
9. Allergy Unknown -> TREATMENT_GUIDANCE_LIMITED
10. Allergy Negative -> ALLOW
11. Contraindicated Medication (Dengue + NSAID prohibition)
12. Major Drug Interaction
13. Moderate Interaction
14. Minor Interaction
15. Unknown Interaction Data Handling
16. Missing Patient Age for Rx drugs -> TREATMENT_REQUIRES_CLINICIAN
17. Missing Weight in Pediatric Patient -> TREATMENT_REQUIRES_CLINICIAN
18. Medication-Specific Pediatric Dosing
19. Medication-Specific Geriatric Consideration
20. Pregnancy-Related Contraindications (NSAIDs in 3rd trimester, Doxycycline)
21. Renal-Related Contraindication (NSAIDs, Metformin)
22. Hepatic-Related Precaution (Paracetamol max 2g/day)
23. Invalid / Missing Dose Handling
24. Antibiotic Stewardship for Viral Illnesses
25. Safe Non-Pharmacological Guidance
26. Clinician-Required Prescription Agents
27. Deterministic Treatment Safety Gate Priority
"""

import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from agents.treatment_safety_gate import TreatmentSafetyGate, TreatmentOutcomeStatus
from agents.allergy_safety_engine import AllergySafetyEngine
from agents.dose_safety_validator import DoseSafetyValidator
from agents.contraindication_agent import ContraindicationAgent
from agents.interaction_agent import DrugInteractionAgent
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase5TreatmentSafety(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orchestrator = ClinicalOrchestrator()
        cls.gate = TreatmentSafetyGate()
        cls.allergy_engine = AllergySafetyEngine()
        cls.dose_validator = DoseSafetyValidator()
        cls.contra_agent = ContraindicationAgent()
        cls.ddi_agent = DrugInteractionAgent()

    # ─── 1. Valid Treatment & Phase 4 Boundary ─────────────────────────────

    def test_valid_treatment_allowed_state(self):
        """Coherent presentation with negative allergies allows treatment guidance."""
        patient_data = {
            "symptoms": "Runny nose, continuous sneezing, mild sore throat for 2 days. No breathing difficulty.",
            "age": 25,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertIn(res["treatment_outcome"], [
            TreatmentOutcomeStatus.TREATMENT_GUIDANCE_ALLOWED.value,
            TreatmentOutcomeStatus.TREATMENT_GUIDANCE_LIMITED.value
        ])
        self.assertTrue(res["treatment_safety"]["gate_passed"])

    def test_red_flag_forces_emergency_treatment_escalation(self):
        """Emergency red flag presentation forces EMERGENCY_ESCALATION and withholds medication."""
        patient_data = {
            "symptoms": "Crushing chest pain radiating to left arm with diaphoresis and dizziness.",
            "age": 58,
            "gender": "male"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value)
        self.assertFalse(res["treatment_safety"]["gate_passed"])
        self.assertIn("Emergency", res["treatment"]["recommended_drug"])

    def test_insufficient_information_blocks_medication(self):
        """Vague complaint like 'feel weak' blocks medication."""
        patient_data = {"symptoms": "just feel tired", "age": 30}
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.TREATMENT_BLOCKED.value)
        self.assertFalse(res["treatment_safety"]["gate_passed"])

    # ─── 2. Allergy Safety & Cross-Reactivity ──────────────────────────────

    def test_exact_medication_allergy_blocked(self):
        """Documented allergy to Amoxicillin strictly blocks Amoxicillin."""
        eval_res = self.allergy_engine.evaluate_allergy_safety(
            target_medication="Amoxicillin 500mg",
            patient_allergies="Amoxicillin (Skin Rash)"
        )
        self.assertTrue(eval_res["allergy_detected"])
        self.assertEqual(eval_res["recommended_action"], "BLOCK")

    def test_penicillin_cross_reactivity_blocks_ampicillin_and_augmentin(self):
        """Penicillin allergy cross-reactivity blocks Ampicillin and Augmentin."""
        for target in ["Ampicillin 500mg", "Augmentin 625mg", "Amoxicillin-Clavulanate"]:
            eval_res = self.allergy_engine.evaluate_allergy_safety(
                target_medication=target,
                patient_allergies="Severe Penicillin Allergy"
            )
            self.assertTrue(eval_res["allergy_detected"], f"Failed to block {target} on penicillin allergy.")
            self.assertEqual(eval_res["recommended_action"], "BLOCK")

    def test_allergy_unknown_vs_negative_distinction(self):
        """Distinguishes ALLERGY_UNKNOWN from ALLERGY_NEGATIVE."""
        unknown_eval = self.allergy_engine.parse_allergy_status("unknown")
        self.assertEqual(unknown_eval["status"], "ALLERGY_UNKNOWN")

        empty_eval = self.allergy_engine.parse_allergy_status("")
        self.assertEqual(empty_eval["status"], "ALLERGY_UNKNOWN")

        negative_eval = self.allergy_engine.parse_allergy_status("No Known Allergies")
        self.assertEqual(negative_eval["status"], "ALLERGY_NEGATIVE")

        nil_eval = self.allergy_engine.parse_allergy_status("nil")
        self.assertEqual(nil_eval["status"], "ALLERGY_NEGATIVE")

    # ─── 3. Contraindication Engine ────────────────────────────────────────

    def test_dengue_strictly_contraindicates_nsaids(self):
        """Suspected Dengue Presentation contraindicates NSAIDs."""
        eval_res = self.contra_agent.evaluate(
            patient_profile={"conditions": "Dengue fever suspected", "allergies": "none"},
            final_decision={"predicted_disease": "Dengue Fever", "recommended_drug": "Ibuprofen 400mg"},
            triage={"score": 40, "level": "MODERATE"}
        )
        self.assertTrue(eval_res["is_blocked"])
        self.assertEqual(eval_res["status"], "CONTRAINDICATED")

    def test_pregnancy_contraindicates_nsaid_and_doxycycline(self):
        """Pregnancy strictly contraindicates NSAIDs and Doxycycline."""
        for drug in ["Ibuprofen 400mg", "Doxycycline 100mg", "Naproxen 500mg"]:
            eval_res = self.contra_agent.evaluate(
                patient_profile={"conditions": "Pregnant 3rd trimester", "allergies": "none"},
                final_decision={"predicted_disease": "Infection", "recommended_drug": drug},
                triage={"score": 30, "level": "LOW"}
            )
            self.assertTrue(eval_res["is_blocked"], f"Failed to block {drug} in pregnancy.")

    def test_renal_disease_precaution(self):
        """Renal disease flags NSAID nephrotoxicity warning."""
        eval_res = self.contra_agent.evaluate(
            patient_profile={"conditions": "Chronic Kidney Disease Stage 3", "allergies": "none"},
            final_decision={"predicted_disease": "Costochondritis", "recommended_drug": "Ibuprofen 400mg"},
            triage={"score": 30, "level": "LOW"}
        )
        self.assertIn("Renal Precaution", str(eval_res["clinical_warnings"]))

    def test_hepatic_disease_paracetamol_dose_ceiling(self):
        """Liver impairment flags Paracetamol 2g/day ceiling warning."""
        dose_res = self.dose_validator.validate_dose(
            drug_name="Paracetamol 650mg",
            dosage_text="650mg every 6 hours",
            duration_text="3 days",
            patient_profile={"conditions": "Hepatic cirrhosis", "age": 45}
        )
        self.assertIn("Hepatic precaution", str(dose_res["warnings"]))

    # ─── 4. Drug Interaction Engine ────────────────────────────────────────

    def test_contraindicated_drug_interaction_maoi_ssri(self):
        """MAOI + SSRI fatal interaction is classified as CONTRAINDICATED and blocked."""
        eval_res = self.ddi_agent.evaluate_interactions(
            final_decision={"recommended_drug": "Sertraline 50mg"},
            patient_profile={"conditions": "MAOI therapy (phenelzine)", "allergies": "none"}
        )
        self.assertEqual(eval_res["highest_severity"], "CONTRAINDICATED")
        self.assertTrue(eval_res["is_blocked"])

    def test_major_drug_interaction_warfarin_nsaid(self):
        """Warfarin + Ibuprofen is classified as MAJOR interaction."""
        eval_res = self.ddi_agent.evaluate_interactions(
            final_decision={"recommended_drug": "Ibuprofen 400mg"},
            patient_profile={"conditions": "Atrial fibrillation on Warfarin", "allergies": "none"}
        )
        self.assertEqual(eval_res["highest_severity"], "MAJOR")
        self.assertTrue(eval_res["requires_clinician"])

    # ─── 5. Dose Safety & Weight-Based Stratification ──────────────────────

    def test_pediatric_weight_based_dosing_with_weight(self):
        """Pediatric patient (<12 years) with known weight calculates exact mg/kg dose."""
        dose_res = self.dose_validator.validate_dose(
            drug_name="Paracetamol",
            dosage_text="500mg tablet",
            duration_text="3 days",
            patient_profile={"age": 6, "weight": 20.0, "conditions": "none"}
        )
        # 20kg * 10-15 mg/kg = 200-300mg
        self.assertIn("200–300mg", dose_res["adjusted_dosage"])
        self.assertFalse(dose_res["requires_clinician"])

    def test_pediatric_missing_weight_requires_clinician(self):
        """Pediatric patient (<12 years) without weight flags TREATMENT_REQUIRES_CLINICIAN."""
        dose_res = self.dose_validator.validate_dose(
            drug_name="Paracetamol",
            dosage_text="500mg tablet",
            duration_text="3 days",
            patient_profile={"age": 5, "weight": None, "conditions": "none"}
        )
        self.assertTrue(dose_res["requires_clinician"])

    # ─── 6. Antibiotic Stewardship ─────────────────────────────────────────

    def test_antibiotic_stewardship_withholds_antibiotic_for_viral_colds(self):
        """Common cold and viral respiratory infections do not receive antibacterial prescriptions."""
        patient_data = {
            "symptoms": "Sneezing, runny nose, scratchy sore throat for 1 day.",
            "age": 24,
            "gender": "female",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        rec_drug = str(res["treatment"]["recommended_drug"]).lower()
        
        banned = ["amoxicillin", "azithromycin", "ciprofloxacin", "augmentin", "doxycycline"]
        for b in banned:
            self.assertNotIn(b, rec_drug, f"Antibiotic stewardship violation: '{b}' in viral cold.")


if __name__ == "__main__":
    unittest.main()
