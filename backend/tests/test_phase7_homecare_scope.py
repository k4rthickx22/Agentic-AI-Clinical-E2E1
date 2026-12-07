"""
Phase 7 Test Suite 1: Home-Care Clinical Scope Gate & Exclusion Tests
"""

import unittest
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus
from agents.evidence_model import ClinicalEvidence, FindingState


class TestPhase7HomeCareScope(unittest.TestCase):

    def setUp(self):
        self.scope_gate = HomeCareScopeGate()

    def test_red_flag_emergency_escalation(self):
        ev = ClinicalEvidence(raw_symptoms_text="Crushing chest pain and left arm numbness")
        res = self.scope_gate.evaluate_scope("Myocardial Infarction", ev, ["Crushing chest pain radiating to arm"])
        self.assertEqual(res["status"], ScopeStatus.EMERGENCY_ESCALATION.value)
        self.assertFalse(res["home_care_eligible"])

    def test_dengue_requires_diagnostic_testing(self):
        ev = ClinicalEvidence(raw_symptoms_text="High fever, severe retro-orbital eye pain, bleeding gums")
        ev.set_finding("fever", FindingState.POSITIVE)
        res = self.scope_gate.evaluate_scope("Dengue Fever", ev, [])
        self.assertEqual(res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)
        self.assertFalse(res["home_care_eligible"])
        self.assertTrue(any("Dengue" in t for t in res.get("suggested_tests", [])))

    def test_pneumonia_urgent_medical_evaluation(self):
        ev = ClinicalEvidence(raw_symptoms_text="Productive cough with rusty sputum and fever")
        res = self.scope_gate.evaluate_scope("Pneumonia", ev, [])
        self.assertEqual(res["status"], ScopeStatus.URGENT_MEDICAL_EVALUATION.value)
        self.assertFalse(res["home_care_eligible"])

    def test_uncomplicated_tension_headache_eligible(self):
        ev = ClinicalEvidence(raw_symptoms_text="Dull band-like pressure across forehead, no fever, no vision changes")
        ev.set_finding("headache", FindingState.POSITIVE)
        ev.set_finding("fever", FindingState.NEGATIVE)
        res = self.scope_gate.evaluate_scope("Tension Headache", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)
        self.assertTrue(res["home_care_eligible"])
        self.assertIn("Tension-Type Headache", res["condition"])

    def test_uncomplicated_common_cold_eligible(self):
        ev = ClinicalEvidence(raw_symptoms_text="Runny nose, sneezing, mild cough, no breathlessness")
        ev.set_finding("cough", FindingState.POSITIVE)
        ev.set_finding("runny_nose", FindingState.POSITIVE)
        res = self.scope_gate.evaluate_scope("Common Cold", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)
        self.assertTrue(res["home_care_eligible"])

    def test_generalized_body_pain_without_fever_clarification_needs_info(self):
        ev = ClinicalEvidence(raw_symptoms_text="Severe muscle soreness, generalized body pain, joint aches, stiffness")
        res = self.scope_gate.evaluate_scope("Muscle Strain", ev, [])
        self.assertEqual(res["status"], ScopeStatus.NEEDS_MORE_INFORMATION.value)
        self.assertFalse(res["home_care_eligible"])

    def test_generalized_body_pain_with_exertion_eligible(self):
        ev = ClinicalEvidence(raw_symptoms_text="Severe muscle soreness after heavy gym lifting, no fever")
        ev.set_finding("physical_exertion_trigger", FindingState.POSITIVE)
        ev.set_finding("fever", FindingState.NEGATIVE)
        res = self.scope_gate.evaluate_scope("Muscle Strain", ev, [])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)
        self.assertTrue(res["home_care_eligible"])


if __name__ == "__main__":
    unittest.main()
