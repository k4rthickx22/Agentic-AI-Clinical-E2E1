"""
Phase 7 Test Suite 4: Diagnostic Accuracy, Safety & Out-of-Scope Disease Rejection Tests
"""

import unittest
from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus
from agents.evidence_model import ClinicalEvidence


class TestPhase7DiagnosticAccuracy(unittest.TestCase):

    def setUp(self):
        self.scope_gate = HomeCareScopeGate()

    def test_malaria_out_of_scope_rejection(self):
        ev = ClinicalEvidence(raw_symptoms_text="Cyclical spiking high fever with rigors and sweating")
        res = self.scope_gate.evaluate_scope("Malaria", ev, [])
        self.assertFalse(res["home_care_eligible"])
        self.assertEqual(res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)

    def test_typhoid_out_of_scope_rejection(self):
        ev = ClinicalEvidence(raw_symptoms_text="Step-ladder fever, severe headache, malaise, abdominal rose spots")
        res = self.scope_gate.evaluate_scope("Typhoid Fever", ev, [])
        self.assertFalse(res["home_care_eligible"])
        self.assertEqual(res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)

    def test_diabetes_chronic_clinician_review(self):
        ev = ClinicalEvidence(raw_symptoms_text="Frequent urination, excessive thirst, and unexplained weight loss")
        res = self.scope_gate.evaluate_scope("Diabetes Type 2", ev, [])
        self.assertFalse(res["home_care_eligible"])
        self.assertEqual(res["status"], ScopeStatus.CLINICIAN_REVIEW.value)

    def test_costochondritis_in_scope_without_cardiac_flags(self):
        ev = ClinicalEvidence(raw_symptoms_text="Sharp pain when pressing on chest ribs after workout, no radiating pain, no sweating")
        res = self.scope_gate.evaluate_scope("Costochondritis", ev, [])
        self.assertTrue(res["home_care_eligible"])
        self.assertEqual(res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)


if __name__ == "__main__":
    unittest.main()
