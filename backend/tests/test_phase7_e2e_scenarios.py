"""
Phase 7 Test Suite 3: End-to-End Home-Care Scenarios (Headache, Cough, Body Pain, Reflux, Red Flags)
"""

import unittest
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase7E2EScenarios(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orchestrator = ClinicalOrchestrator()

    def test_e2e_headache_uncomplicated_tension(self):
        payload = {
            "symptoms": "Dull band-like pressure on both sides of head for 2 days, no fever, no vomiting, no vision loss",
            "age": 28,
            "gender": "female",
            "allergies": "none",
            "conditions": "none",
            "question_answers": {
                "q_headache_onset": "No, it began gradually",
                "q_headache_fever": "No",
                "q_headache_neuro": "No",
                "q_headache_location": "Both sides / forehead / tight band"
            }
        }
        res = self.orchestrator.run_pipeline(payload)
        self.assertTrue(res["homecare_scope"]["home_care_eligible"])
        self.assertIn("Tension", res["primary_diagnosis"]["disease"])
        self.assertEqual(res["treatment_outcome"], "TREATMENT_GUIDANCE_ALLOWED")

    def test_e2e_headache_thunderclap_red_flag(self):
        payload = {
            "symptoms": "Sudden thunderclap worst headache of my life that peaked in 10 seconds with neck stiffness",
            "age": 35,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(payload)
        self.assertEqual(res["outcome_status"], "RED_FLAG_ESCALATION")
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertIn(res["treatment_outcome"], ["TREATMENT_BLOCKED", "EMERGENCY_ESCALATION"])

    def test_e2e_cough_common_cold_uncomplicated(self):
        payload = {
            "symptoms": "Runny nose, clear mucus, sneezing, scratchy throat for 2 days",
            "age": 25,
            "gender": "male",
            "allergies": "none",
            "conditions": "none",
            "question_answers": {
                "q_cold_breathlessness": "No",
                "q_cold_mucus_blood": "No",
                "q_cold_fever": "No fever or mild warmth"
            }
        }
        res = self.orchestrator.run_pipeline(payload)
        self.assertTrue(res["homecare_scope"]["home_care_eligible"])
        self.assertTrue(any(c in res["primary_diagnosis"]["disease"] for c in ["Common Cold", "Upper Respiratory"]))
        self.assertEqual(res["treatment_outcome"], "TREATMENT_GUIDANCE_ALLOWED")

    def test_e2e_body_pain_muscle_strain_with_answers(self):
        payload = {
            "symptoms": "Severe muscle soreness and stiffness after heavy gym workout, no fever",
            "age": 28,
            "gender": "male",
            "allergies": "none",
            "conditions": "none",
            "question_answers": {
                "q_bodypain_fever": "No",
                "q_bodypain_trigger": "Yes, unaccustomed heavy physical exercise",
                "q_bodypain_joint_swelling": "No",
                "q_bodypain_bleeding": "No"
            }
        }
        res = self.orchestrator.run_pipeline(payload)
        self.assertTrue(res["homecare_scope"]["home_care_eligible"])
        self.assertIn(res["primary_diagnosis"]["disease"], ["Muscle Strain", "Acute Musculoskeletal Strain"])
        self.assertEqual(res["treatment_outcome"], "TREATMENT_GUIDANCE_ALLOWED")

    def test_e2e_body_pain_febrile_routes_to_testing(self):
        payload = {
            "symptoms": "Severe muscle soreness, generalized body pain, joint aches, stiffness, and physical fatigue.",
            "age": 30,
            "gender": "male",
            "allergies": "none",
            "conditions": "none",
            "question_answers": {
                "q_strain_fever": "Yes, I have a fever"
            }
        }
        res = self.orchestrator.run_pipeline(payload)
        self.assertFalse(res["homecare_scope"]["home_care_eligible"])
        self.assertEqual(res["treatment_outcome"], "TREATMENT_BLOCKED")
        self.assertTrue(len(res.get("diagnostic_tests", [])) > 0)


if __name__ == "__main__":
    unittest.main()
