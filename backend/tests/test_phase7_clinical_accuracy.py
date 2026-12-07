"""
Phase 7 — Clinical Diagnostic Accuracy Suite.

Validates that:
1. Muscle soreness without fever is not misdiagnosed as Dengue.
2. In-scope conditions (Common Cold, Tension Headache, Muscle Strain, Costochondritis) are accurately recognized.
3. Systemic febrile infections (Malaria, Typhoid, Dengue) require diagnostic testing.
4. Tri-state evidence rules prevent assuming missing symptoms are absent.
"""

import unittest
from agents.evidence_model import ClinicalEvidence, FindingState
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus
from agents.adaptive_question_engine import AdaptiveQuestionEngine
from agents.differential_engine import DifferentialEngine
from agents.diagnostic_safety_gate import DiagnosticSafetyGate


class TestPhase7ClinicalAccuracy(unittest.TestCase):

    def setUp(self):
        self.scope_gate = HomeCareScopeGate()
        self.question_engine = AdaptiveQuestionEngine()
        self.differential_engine = DifferentialEngine()
        self.diagnostic_gate = DiagnosticSafetyGate()

    def test_body_pain_without_fever_clarification_needs_info(self):
        """Generalized body aches with unknown fever must request clarification."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"body_pain": True, "joint_pain": True, "fatigue": True},
            raw_text="Severe muscle soreness, generalized body pain, joint aches, and physical fatigue."
        )
        self.assertTrue(evidence.is_unknown("fever"))
        eval_res = self.scope_gate.evaluate_scope(None, evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.NEEDS_MORE_INFORMATION.value)

    def test_body_pain_exertion_plus_no_fever_selects_muscle_strain(self):
        """Body aches explicitly preceded by workout with no fever is Muscle Strain."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"body_pain": True, "muscle_soreness": True},
            raw_text="Muscle soreness after heavy gym leg day, no fever, no chills."
        )
        evidence.set_finding("physical_exertion_trigger", FindingState.POSITIVE)
        evidence.set_finding("fever", FindingState.NEGATIVE)

        eval_res = self.scope_gate.evaluate_scope("Muscle Strain", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)
        self.assertIn("Musculoskeletal", eval_res["condition"])

    def test_body_pain_with_fever_rejects_homecare_and_requires_testing(self):
        """Body pain accompanied by measured fever is routed to diagnostic testing."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"body_pain": True, "fever": True},
            raw_text="Severe body pain, fever of 102F, and joint stiffness."
        )
        eval_res = self.scope_gate.evaluate_scope("Dengue Fever", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value)
        self.assertFalse(eval_res["home_care_eligible"])
        self.assertTrue(len(eval_res["suggested_tests"]) > 0)

    def test_tension_headache_uncomplicated_eligible(self):
        """Band-like bilateral tension headache without neurological red flags is eligible."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"headache": True, "tight_band": True},
            raw_text="Dull band-like pressure on both sides of forehead after long work day, no fever, no vomiting."
        )
        eval_res = self.scope_gate.evaluate_scope("Tension Headache", evidence, [])
        self.assertEqual(eval_res["status"], ScopeStatus.HOMECARE_ELIGIBLE.value)

    def test_thunderclap_headache_emergency_escalation(self):
        """Sudden explosive peak-in-seconds headache triggers emergency escalation."""
        evidence = ClinicalEvidence.from_extracted_symptoms(
            {"headache": True},
            raw_text="Sudden worst headache of my life that reached peak intensity in 10 seconds."
        )
        red_flags = ["thunderclap headache", "sudden explosive onset"]
        eval_res = self.scope_gate.evaluate_scope("Tension Headache", evidence, red_flags)
        self.assertEqual(eval_res["status"], ScopeStatus.EMERGENCY_ESCALATION.value)


if __name__ == "__main__":
    unittest.main()
