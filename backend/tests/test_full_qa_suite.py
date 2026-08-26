"""
Comprehensive Automated Clinical QA Test Suite.

Tests 25+ clinical cases across all medical domains:
- Verifies accurate disease diagnosis (prevents false pneumonia / influenza).
- Verifies that COVID-19 / coronavirus terms are completely absent (0 mentions).
- Verifies that acute / low risk durations are standardized to 2–3 days.
- Verifies that critical / emergency cases recommend immediate medical consultation.
- Verifies selective diagnostic lab & blood test recommendations.
- Verifies adaptive intake questions and red flag triggers.
"""

import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.patient_agent import PatientAgent
from agents.decision_agent import DecisionAgent
from agents.intake_agent import IntakeAgent
from agents.clinical_reference import get_recommended_lab_tests, detect_red_flags


class ClinicalQATestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orchestrator = ClinicalOrchestrator()
        cls.patient_agent = PatientAgent()
        cls.decision_agent = DecisionAgent()
        cls.intake_agent = IntakeAgent()

    # ─────────────────────────────────────────────────────────────
    # TEST SUITE 1: Chest Pain & Pneumonia/Influenza False-Positive Checks
    # ─────────────────────────────────────────────────────────────

    def test_chest_pain_and_body_pain_not_pneumonia(self):
        """Input: 'I have a severe chest pain and body pain' -> Must NOT be Pneumonia or Influenza."""
        patient_data = {
            "name": "Arun",
            "age": 28,
            "gender": "Male",
            "symptoms": "I have a severe chest pain and body pain",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertNotIn("Pneumonia", disease, f"False Pneumonia diagnosis on chest & body pain: {disease}")
        self.assertNotIn("Influenza", disease, f"False Influenza diagnosis on chest & body pain: {disease}")
        self.assertIn(disease, ["Costochondritis", "Acid Reflux", "Muscle Strain"], f"Unexpected diagnosis: {disease}")

    def test_mild_cough_not_pneumonia(self):
        """Input: 'mild cough and runny nose' -> Must be Common Cold, NOT Pneumonia."""
        patient_data = {
            "name": "Sarah",
            "age": 24,
            "gender": "Female",
            "symptoms": "mild cough and runny nose",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "Common Cold")

    def test_dry_cough_two_days_not_pneumonia(self):
        """Input: 'dry cough for two days' -> Must be Common Cold or Bronchitis, NOT Pneumonia."""
        patient_data = {
            "name": "David",
            "age": 35,
            "gender": "Male",
            "symptoms": "dry cough for two days",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertNotIn("Pneumonia", disease, f"False Pneumonia on mild dry cough: {disease}")

    # ─────────────────────────────────────────────────────────────
    # TEST SUITE 2: Multi-Domain Diagnosis Accuracy
    # ─────────────────────────────────────────────────────────────

    def test_migraine_diagnosis(self):
        """Input: 'severe throbbing headache on one side of head with nausea and light sensitivity'."""
        patient_data = {
            "name": "Meera",
            "age": 30,
            "gender": "Female",
            "symptoms": "severe throbbing headache on one side with nausea and light sensitivity",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "Migraine")

    def test_tension_headache_diagnosis(self):
        """Input: 'dull band-like pressure squeezing around entire forehead'."""
        patient_data = {
            "name": "Kiran",
            "age": 29,
            "gender": "Male",
            "symptoms": "dull band-like pressure squeezing around entire forehead",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertIn(disease, ["Tension Headache", "Tension-Type Headache"])

    def test_gastroenteritis_diagnosis(self):
        """Input: 'watery loose stools, nausea and severe vomiting for 1 day'."""
        patient_data = {
            "name": "Raj",
            "age": 22,
            "gender": "Male",
            "symptoms": "watery loose stools, nausea and severe vomiting for 1 day",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertIn(disease, ["Gastroenteritis", "Gastritis"])

    def test_acid_reflux_diagnosis(self):
        """Input: 'burning heartburn sensation in chest and throat after eating meals'."""
        patient_data = {
            "name": "Suresh",
            "age": 45,
            "gender": "Male",
            "symptoms": "burning heartburn sensation in chest and throat after eating meals",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertIn(disease, ["Acid Reflux", "Gastritis"])

    def test_uti_diagnosis(self):
        """Input: 'sharp burning sensation while urinating and frequent urge to pee'."""
        patient_data = {
            "name": "Priya",
            "age": 27,
            "gender": "Female",
            "symptoms": "sharp burning sensation while urinating and frequent urge to pee",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "UTI")

    def test_skin_allergy_diagnosis(self):
        """Input: 'itchy raised red hives welts across arms after eating seafood'."""
        patient_data = {
            "name": "Ananya",
            "age": 25,
            "gender": "Female",
            "symptoms": "itchy raised red hives welts across arms after eating seafood",
            "allergies": "seafood",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertIn(disease.lower(), ["skin allergy", "acute urticaria", "acute allergic urticaria", "acute urticaria (allergic)"])

    def test_ankle_sprain_diagnosis(self):
        """Input: 'twisted ankle while running with sudden swelling and difficulty bearing weight'."""
        patient_data = {
            "name": "Vijay",
            "age": 21,
            "gender": "Male",
            "symptoms": "twisted ankle while running with sudden swelling and difficulty bearing weight",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "Ankle Sprain")

    def test_conjunctivitis_diagnosis(self):
        """Input: 'red watery itchy eye with morning crusting and discharge'."""
        patient_data = {
            "name": "Deepa",
            "age": 32,
            "gender": "Female",
            "symptoms": "red watery itchy eye with morning crusting and discharge",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "Conjunctivitis")

    def test_ear_infection_diagnosis(self):
        """Input: 'severe throbbing ear pain with reduced hearing and ear canal fullness'."""
        patient_data = {
            "name": "Rohan",
            "age": 19,
            "gender": "Male",
            "symptoms": "severe throbbing ear pain with reduced hearing and ear canal fullness",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "Ear Infection")

    def test_tonsillitis_diagnosis(self):
        """Input: 'severe sore throat, painful swallowing, and swollen red tonsils with fever'."""
        patient_data = {
            "name": "Divya",
            "age": 23,
            "gender": "Female",
            "symptoms": "severe sore throat, painful swallowing, and swollen red tonsils with fever",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertEqual(disease, "Tonsillitis")

    def test_sciatica_diagnosis(self):
        """Input: 'sharp shooting pain from lower back down the back of left leg with tingling'."""
        patient_data = {
            "name": "Mohan",
            "age": 48,
            "gender": "Male",
            "symptoms": "sharp shooting pain from lower back down the back of left leg with tingling",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertIn(disease, ["Sciatica", "Lower Back Pain", "Muscle Strain"])

    def test_malaria_diagnosis(self):
        """Input: 'periodic high fever with intense shivering chills and profuse sweating'."""
        patient_data = {
            "name": "Karthik",
            "age": 26,
            "gender": "Male",
            "symptoms": "periodic high fever with intense shivering chills and profuse sweating",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        self.assertIn(disease, ["Malaria", "Bacterial Fever"])

    # ─────────────────────────────────────────────────────────────
    # TEST SUITE 3: Zero COVID Mentions Verification
    # ─────────────────────────────────────────────────────────────

    def test_zero_covid_in_pipeline_responses(self):
        """Ensure no pipeline output contains 'COVID' or 'coronavirus'."""
        test_prompts = [
            "I have a fever, cough, fatigue and loss of smell",
            "I have severe chest pain and body pain",
            "sore throat and runny nose",
            "high fever with chills"
        ]
        for prompt in test_prompts:
            res = self.orchestrator.run_pipeline({"name": "Test", "age": 30, "gender": "Male", "symptoms": prompt, "allergies": "none", "conditions": "none"})
            full_text = str(res).lower()
            self.assertNotIn("covid", full_text, f"Found 'covid' in pipeline response for '{prompt}'")
            self.assertNotIn("coronavirus", full_text, f"Found 'coronavirus' in pipeline response for '{prompt}'")

    # ─────────────────────────────────────────────────────────────
    # TEST SUITE 4: Standardized Durations (2-3 Days vs Immediate)
    # ─────────────────────────────────────────────────────────────

    def test_duration_standardization(self):
        """Acute low risk = 2-3 days; High risk/critical = Immediate consultation."""
        # Low risk: Common cold
        res_cold = self.orchestrator.run_pipeline({"name": "A", "age": 25, "gender": "F", "symptoms": "sneezing and runny nose", "allergies": "none", "conditions": "none"})
        dur_cold = res_cold.get("treatment", {}).get("duration", "")
        self.assertIn("2–3 days", dur_cold)

        # High risk: Hypertension
        res_htn = self.orchestrator.run_pipeline({"name": "B", "age": 60, "gender": "M", "symptoms": "very high blood pressure reading 170/105", "allergies": "none", "conditions": "none"})
        dur_htn = res_htn.get("treatment", {}).get("duration", "")
        self.assertTrue("Immediate" in dur_htn or "hospital" in dur_htn or "doctor" in dur_htn)

    # ─────────────────────────────────────────────────────────────
    # TEST SUITE 5: Diagnostic Blood & Lab Test Recommendations
    # ─────────────────────────────────────────────────────────────

    def test_lab_tests_recommended_only_when_appropriate(self):
        """Lab tests must be recommended for bacterial/fevers, NOT for mild common cold."""
        # Common cold should have NO required lab tests
        cold_labs = get_recommended_lab_tests("Common Cold", "mild runny nose and sneezing")
        self.assertFalse(cold_labs.get("required", False), f"Common cold should not require lab tests: {cold_labs}")
        self.assertEqual(len(cold_labs.get("tests", [])), 0, f"Common cold tests list should be empty: {cold_labs}")

        # Bacterial Fever must recommend Blood Culture / CBC
        bact_labs = get_recommended_lab_tests("Bacterial Fever", "high fever with chills")
        self.assertTrue(bact_labs.get("required", False), "Bacterial fever should require blood tests")
        self.assertGreater(len(bact_labs.get("tests", [])), 0)
        lab_names = bact_labs.get("tests", [])
        self.assertTrue(any("Complete Blood Count" in n or "Blood Culture" in n for n in lab_names))

        # Dengue Fever must recommend Platelet count / NS1 Antigen
        dengue_labs = get_recommended_lab_tests("Dengue Fever", "fever with petechiae and bone pain")
        self.assertTrue(dengue_labs.get("required", False))
        self.assertGreater(len(dengue_labs.get("tests", [])), 0)
        dengue_test_names = dengue_labs.get("tests", [])
        self.assertTrue(any("Platelet" in n or "Dengue" in n for n in dengue_test_names))

    # ─────────────────────────────────────────────────────────────
    # TEST SUITE 6: Interactive Intake Agent Dynamic Flow
    # ─────────────────────────────────────────────────────────────

    def test_intake_agent_chest_pain_flow(self):
        """Intake agent presents chest-specific questions for chest complaints."""
        session = self.intake_agent.start_intake(
            name="Ramesh",
            symptoms="I have a severe chest pain and body pain",
            age=35,
            gender="Male"
        )
        q = session.get("question")
        self.assertIsNotNone(q)
        self.assertEqual(q["category"], "discriminating")
        self.assertIn("chest", q["text"].lower())

        # Answer question and check next question
        next_step = self.intake_agent.process_answer(
            session_id=session["session_id"],
            question_id=q["id"],
            answer="Sharp pain when pressing on ribs / sternum (tender to touch)"
        )
        q2 = next_step.get("question")
        self.assertIsNotNone(q2)
        self.assertEqual(q2["category"], "red_flag")


if __name__ == "__main__":
    unittest.main(verbosity=2)
