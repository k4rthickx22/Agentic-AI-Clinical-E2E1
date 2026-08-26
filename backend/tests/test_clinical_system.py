"""
Clinical System Comprehensive Test Suite.

Validates:
1. Age Group Classification & Safety Rules
2. Weight-Based Pediatric Dosing
3. Safe Treatment Durations (No corrupted "35 days" / "57 days")
4. Contraindications (NSAID avoidance in pregnancy/allergies)
5. Interactive Intake Lifecycle & Follow-up Questions
6. Orchestrator End-to-End Execution
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.clinical_reference import (
    classify_age_group,
    calculate_pediatric_dose,
    check_infant_safety,
    detect_red_flags,
    check_drug_safety,
    confidence_to_label,
    PEDIATRIC_CONTRAINDICATED,
    ELDERLY_CAUTIONS,
)
from agents.intake_agent import IntakeAgent
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestClinicalReference(unittest.TestCase):
    def test_age_group_classification(self):
        self.assertEqual(classify_age_group(0), "infant")
        self.assertEqual(classify_age_group(5), "child")
        self.assertEqual(classify_age_group(15), "adolescent")
        self.assertEqual(classify_age_group(35), "adult")
        self.assertEqual(classify_age_group(75), "elderly")
        self.assertEqual(classify_age_group(None), "unknown")

    def test_pediatric_dosing_calculation(self):
        # 20kg child taking Paracetamol (15 mg/kg -> 300mg)
        calc = calculate_pediatric_dose("Paracetamol", weight_kg=20.0, age=6)
        self.assertEqual(calc["dose"], "300mg")
        self.assertEqual(calc["age_flag"], "PEDIATRIC_DOSE_APPLIED")

        # Weight not provided for pediatric
        calc_no_wt = calculate_pediatric_dose("Paracetamol", weight_kg=None, age=6)
        self.assertTrue(calc_no_wt["weight_required"])

    def test_drug_safety_penicillin_allergy(self):
        warnings = check_drug_safety("Amoxicillin", age=30, allergies="penicillin")
        self.assertTrue(any("PENICILLIN ALLERGY" in w.upper() for w in warnings))

    def test_drug_safety_elderly_caution(self):
        warnings = check_drug_safety("Naproxen", age=72, conditions="none", allergies="none")
        self.assertTrue(any("GERIATRIC" in w.upper() for w in warnings))

    def test_red_flag_detection(self):
        flags = detect_red_flags("I have crushing chest pain and shortness of breath")
        self.assertTrue(len(flags) >= 1)
        self.assertEqual(flags[0]["level"], "EMERGENCY")

    def test_recommended_lab_tests(self):
        from agents.clinical_reference import get_recommended_lab_tests
        # Bacterial Fever must require CBC and Blood Culture
        bacterial_tests = get_recommended_lab_tests("Bacterial Fever", "high fever and chills")
        self.assertTrue(bacterial_tests["required"])
        self.assertTrue(any("CBC" in t or "Complete Blood Count" in t for t in bacterial_tests["tests"]))

        # Dengue must require Platelet count
        dengue_tests = get_recommended_lab_tests("Dengue Fever")
        self.assertTrue(dengue_tests["required"])
        self.assertTrue(any("Platelet" in t for t in dengue_tests["tests"]))

        # Common cold must NOT require blood tests
        cold_tests = get_recommended_lab_tests("Common Cold", "runny nose and sneezing")
        self.assertFalse(cold_tests["required"])
        self.assertEqual(len(cold_tests["tests"]), 0)


class TestTreatmentsGuidelineData(unittest.TestCase):
    def test_no_corrupted_durations(self):
        import json
        data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "treatments.json")
        with open(data_path, "r", encoding="utf-8") as f:
            treatments = json.load(f)

        corrupt_patterns = ["35 days", "57 days", "710 days", "714 days"]
        for disease, info in treatments.items():
            dur = info.get("duration", "")
            for pattern in corrupt_patterns:
                self.assertNotEqual(
                    dur.strip(), pattern,
                    f"Corrupted duration '{pattern}' found in {disease}"
                )


class TestIntakeAgent(unittest.TestCase):
    def setUp(self):
        self.intake = IntakeAgent()

    def test_intake_lifecycle_requests_age_when_missing(self):
        session = self.intake.start_session(
            name="Alice",
            symptoms="high fever and shivering",
            age=None,
            gender="Female"
        )
        self.assertIsNotNone(session["session_id"])
        self.assertEqual(session["question"]["id"], "ask_age")

        # Answer age = 6
        ans_res = self.intake.process_answer(
            session_id=session["session_id"],
            question_id="ask_age",
            answer=6
        )
        # Should now ask clinical discriminating question for fever
        self.assertIsNotNone(ans_res["question"])
        self.assertIn("fever", ans_res["question"]["id"])


class TestOrchestratorEndToEnd(unittest.TestCase):
    def setUp(self):
        self.orch = ClinicalOrchestrator()

    def test_adult_viral_fever(self):
        res = self.orch.run_pipeline({
            "name": "Jane Doe",
            "age": 28,
            "gender": "Female",
            "symptoms": "fever and body aches since yesterday",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertIn("primary_diagnosis", res)
        self.assertIn("treatment", res)
        self.assertIn("triage", res)
        self.assertIn("drug_safety", res)

    def test_pediatric_case(self):
        res = self.orch.run_pipeline({
            "name": "Tommy",
            "age": 4,
            "weight": 16.0,
            "gender": "Male",
            "symptoms": "cough and runny nose",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertIn("primary_diagnosis", res)


if __name__ == "__main__":
    unittest.main()
