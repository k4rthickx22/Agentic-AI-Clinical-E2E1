"""
Phase 7 — Home-Care Boundaries Suite.

Verifies strict boundaries between:
1. HOME_CARE_SUPPORTED
2. CLINICIAN_REVIEW_REQUIRED
3. DIAGNOSTIC_TESTING_REQUIRED
4. URGENT_MEDICAL_EVALUATION
5. EMERGENCY_ESCALATION
"""

import unittest
from agents.evidence_model import ClinicalEvidence, FindingState
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus


class TestPhase7HomeCareBoundaries(unittest.TestCase):

    def setUp(self):
        self.scope_gate = HomeCareScopeGate()

    def test_pneumonia_classified_urgent_or_emergency(self):
        """Pneumonia with productive purulent sputum and fever must not be home-care eligible."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"cough": True, "fever": True, "dyspnea": True},
            raw_text="Productive cough with rust-colored sputum, fever, and shortness of breath."
        )
        eval_res = self.scope_gate.evaluate_scope("Pneumonia", evidence, [])
        self.assertFalse(eval_res["home_care_eligible"])
        self.assertIn(eval_res["status"], [ScopeStatus.URGENT_MEDICAL_EVALUATION.value, ScopeStatus.EMERGENCY_ESCALATION.value])

    def test_dengue_fever_requires_lab_testing(self):
        """Suspected dengue fever requires blood tests (CBC, NS1) and cannot be diagnosed at home."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"fever": True, "myalgia": True, "retro_orbital_pain": True},
            raw_text="High fever, severe retro-orbital headache, body aches, and rash."
        )
        eval_res = self.scope_gate.evaluate_scope("Dengue Fever", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)
        self.assertFalse(eval_res["home_care_eligible"])

    def test_malaria_requires_thick_thin_smear(self):
        """Malaria requires blood film/smear examination."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"fever": True, "chills": True, "sweating": True},
            raw_text="Cyclical spiking fevers, shaking chills, profuse sweating."
        )
        eval_res = self.scope_gate.evaluate_scope("Malaria", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)
        self.assertFalse(eval_res["home_care_eligible"])

    def test_typhoid_requires_blood_culture(self):
        """Typhoid fever requires blood culture or Widal confirmation."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"fever": True, "abdominal_pain": True, "headache": True},
            raw_text="Step-ladder persistent fever, abdominal discomfort, malaise."
        )
        eval_res = self.scope_gate.evaluate_scope("Typhoid Fever", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)
        self.assertFalse(eval_res["home_care_eligible"])

    def test_diabetes_type2_requires_clinician_review(self):
        """Type 2 Diabetes is a chronic condition requiring lab monitoring (HbA1c)."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"excessive_thirst": True, "frequent_urination": True},
            raw_text="Polydipsia, frequent nighttime urination, fatigue."
        )
        eval_res = self.scope_gate.evaluate_scope("Diabetes Type 2", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.CLINICIAN_REVIEW.value)
        self.assertFalse(eval_res["home_care_eligible"])

    def test_hypertensive_urgency_requires_clinician_review(self):
        """Essential hypertension requires longitudinal ambulatory blood pressure monitoring."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"elevated_bp": True},
            raw_text="Home BP measured 150/95 mmHg on routine check."
        )
        eval_res = self.scope_gate.evaluate_scope("Hypertension", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.CLINICIAN_REVIEW.value)
        self.assertFalse(eval_res["home_care_eligible"])

    def test_cauda_equina_red_flag_triggers_emergency(self):
        """Back pain with bowel/bladder incontinence triggers immediate emergency escalation."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"back_pain": True, "urinary_incontinence": True},
            raw_text="Severe low back pain with numbness in groin and loss of bladder control."
        )
        red_flags = ["cauda equina syndrome", "loss of bladder control"]
        eval_res = self.scope_gate.evaluate_scope("Lower Back Pain", evidence, red_flags)
        self.assertEqual(eval_res["status"], ScopeStatus.EMERGENCY_ESCALATION.value)


if __name__ == "__main__":
    unittest.main()
