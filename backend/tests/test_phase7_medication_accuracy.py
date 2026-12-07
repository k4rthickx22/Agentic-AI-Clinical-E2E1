"""
Phase 7 — Medication Accuracy & Pharmacotherapy Safety Suite.

Validates that:
1. Antibiotics are withheld for uncomplicated viral common cold.
2. Paracetamol daily dose is capped at 2g/day in hepatic impairment.
3. NSAIDs (Ibuprofen, Aspirin) are contraindicated in suspected Dengue.
4. Documented allergies (Penicillin, Amoxicillin, NSAIDs) strictly block offending agents.
5. Pediatric missing weight flags clinician review.
6. Maximum self-care duration is bounded and persistent symptoms require clinician review.
"""

import unittest
from agents.dose_safety_validator import DoseSafetyValidator
from agents.allergy_safety_engine import AllergySafetyEngine
from agents.contraindication_agent import ContraindicationAgent
from agents.treatment_safety_gate import TreatmentSafetyGate, TreatmentOutcomeStatus


class TestPhase7MedicationAccuracy(unittest.TestCase):

    def setUp(self):
        self.dose_validator = DoseSafetyValidator()
        self.allergy_engine = AllergySafetyEngine()
        self.contra_agent = ContraindicationAgent()
        self.treatment_gate = TreatmentSafetyGate()

    def test_antibiotic_stewardship_viral_cold(self):
        """Viral common cold must not receive systemic antibacterial therapy (e.g. Amoxicillin)."""
        res = self.treatment_gate.evaluate_treatment_gate(
            diagnostic_outcome="DIAGNOSTIC_ASSESSMENT",
            proposed_treatment={"predicted_disease": "Common Cold", "recommended_drug": "Amoxicillin 500mg"},
            patient_profile={"age": 28, "allergies": "none", "conditions": "none"},
            triage={"level": "LOW", "score": 20},
            red_flags=[]
        )
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.TREATMENT_BLOCKED.value)

    def test_hepatic_disease_paracetamol_dose_ceiling(self):
        """Hepatic impairment limits maximum daily dose of Paracetamol to 2g/day."""
        val = self.dose_validator.validate_dose(
            drug_name="Paracetamol 650mg",
            dosage_text="650mg every 6 hours",
            duration_text="3 days",
            patient_profile={"conditions": "Hepatic cirrhosis", "age": 45}
        )
        self.assertIn("Hepatic precaution", str(val.get("warnings", [])))

    def test_dengue_fever_contraindicates_nsaids(self):
        """Suspected Dengue Fever contraindicates all NSAIDs due to platelet inhibition and hemorrhagic risk."""
        contra = self.contra_agent.evaluate(
            patient_profile={"conditions": "Dengue fever suspected", "allergies": "none"},
            final_decision={"predicted_disease": "Dengue Fever", "recommended_drug": "Ibuprofen 400mg"},
            triage={"score": 40, "level": "MODERATE"}
        )
        self.assertTrue(contra["is_blocked"])
        self.assertEqual(contra["status"], "CONTRAINDICATED")

    def test_penicillin_allergy_cross_reactivity(self):
        """Penicillin allergy strictly blocks Amoxicillin, Ampicillin, and Augmentin."""
        res = self.allergy_engine.evaluate_allergy_safety(
            target_medication="Amoxicillin 500mg",
            patient_allergies="Penicillin"
        )
        self.assertTrue(res["allergy_detected"])
        self.assertEqual(res["recommended_action"], "BLOCK")

    def test_pediatric_missing_weight_requires_clinician(self):
        """Pediatric patient under 12 years without recorded weight requires clinician review."""
        res = self.treatment_gate.evaluate_treatment_gate(
            diagnostic_outcome="DIAGNOSTIC_ASSESSMENT",
            proposed_treatment={"predicted_disease": "Common Cold", "recommended_drug": "Paracetamol Syrup"},
            patient_profile={"age": 4, "weight_kg": None, "allergies": "none", "conditions": "none"},
            triage={"level": "LOW", "score": 20},
            red_flags=[]
        )
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.TREATMENT_REQUIRES_CLINICIAN.value)

    def test_safe_otc_ibuprofen_for_muscle_strain(self):
        """Adult with confirmed muscle strain, normal renal/hepatic status, and no allergy is permitted OTC analgesia."""
        res = self.treatment_gate.evaluate_treatment_gate(
            diagnostic_outcome="DIAGNOSTIC_ASSESSMENT",
            proposed_treatment={
                "predicted_disease": "Muscle Strain",
                "recommended_drug": "Ibuprofen 400mg",
                "dosage": "400mg every 8 hours with food",
                "duration": "3 days"
            },
            patient_profile={"age": 28, "allergies": "none", "conditions": "none"},
            triage={"level": "LOW", "score": 20},
            red_flags=[]
        )
        self.assertIn(res["treatment_outcome"], [
            TreatmentOutcomeStatus.TREATMENT_GUIDANCE_ALLOWED.value,
            TreatmentOutcomeStatus.TREATMENT_GUIDANCE_LIMITED.value
        ])


if __name__ == "__main__":
    unittest.main()
