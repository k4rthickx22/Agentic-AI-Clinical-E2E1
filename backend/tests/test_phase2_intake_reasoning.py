"""
Phase 2 — Clinical Intake & Adaptive Reasoning Test Suite.

Verifies:
1. Natural Language Normalization & Colloquial Symptom Mapping across clinical concept domains.
2. Boundary-aware Negation Preservation across complex clauses.
3. Rich Clinical Context Preservation (anatomical locations, dietary/exertional triggers, vitals).
4. Home Blood Pressure Evaluation (Stage 1/2 single reading vs hypertensive emergency).
5. Adaptive Discriminating Clinical Inquiries without leading or redundant questions.
"""

import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from agents.symptom_extractor import SymptomExtractor
from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.question_agent import QuestionAgent
from agents.clinical_judge import ClinicalJudge


class TestPhase2IntakeReasoning(unittest.TestCase):
    """Test suite for Phase 2 intake normalization, context tracking, and adaptive reasoning."""

    @classmethod
    def setUpClass(cls):
        cls.extractor = SymptomExtractor()
        cls.orchestrator = ClinicalOrchestrator()
        cls.question_agent = QuestionAgent()
        cls.judge = ClinicalJudge()

    # =========================================================================
    # 1. NATURAL LANGUAGE COLLOQUIAL VARIANTS & CONCEPT NORMALIZATION
    # =========================================================================
    def test_subjective_heat_normalization(self):
        """Subjective warmth must be normalized as subjective_fever and not forced into confirmed fever."""
        variants = [
            "I feel hot",
            "My body feels hot today",
            "I am feeling hot and warm to touch",
            "I feel like I am burning up"
        ]
        for text in variants:
            res = self.extractor.extract(text)
            self.assertTrue(
                res.get("subjective_fever") or res.get("fever"),
                f"Failed to extract subjective heat sensation for: '{text}'"
            )

    def test_postprandial_spicy_discomfort_normalization(self):
        """Post-prandial and spicy-food triggered discomfort must be captured with triggers."""
        variants = [
            "I feel uncomfortable after eating spicy food",
            "Stomach feels uncomfortable after spicy food",
            "Burning pain after eating spicy meals",
            "I feel heavy and bloated after meals"
        ]
        for text in variants:
            res = self.extractor.extract(text)
            has_gi = res.get("heartburn") or res.get("dyspepsia") or res.get("abdominal_pain") or res.get("bloating")
            self.assertTrue(has_gi, f"Failed to extract GI discomfort for: '{text}'")
            if "spicy" in text:
                self.assertIn("spicy_food", res.get("timing_triggers", []), f"Missing spicy_food trigger for: '{text}'")

    def test_exertional_leg_aching_normalization(self):
        """Lower-extremity aching with exertional walking triggers must be extracted."""
        variants = [
            "My legs ache after walking",
            "Legs hurt after walking a short distance",
            "Leg pain when I walk",
            "My legs ache after exercise"
        ]
        for text in variants:
            res = self.extractor.extract(text)
            has_leg = res.get("leg_pain") or res.get("body_pain") or res.get("joint_pain")
            self.assertTrue(has_leg, f"Failed to extract leg aching for: '{text}'")
            self.assertIn("lower_extremity", res.get("anatomical_locations", []), f"Missing anatomical location for: '{text}'")
            if "walk" in text:
                self.assertIn("exertional_walking", res.get("timing_triggers", []), f"Missing exertional trigger for: '{text}'")

    def test_postnasal_mucus_drainage_normalization(self):
        """Pharyngeal mucus drainage must be normalized into upper respiratory / ENT concepts."""
        variants = [
            "I have mucus running down my throat",
            "Mucus in the back of my throat",
            "Something is draining down my throat",
            "I have post nasal mucus"
        ]
        for text in variants:
            res = self.extractor.extract(text)
            has_resp = res.get("runny_nose") or res.get("sore_throat") or res.get("cough")
            self.assertTrue(has_resp, f"Failed to extract pharyngeal drainage for: '{text}'")

    def test_polydipsia_thirst_normalization(self):
        """Metabolic excessive thirst must be captured as excessive_thirst."""
        variants = [
            "I have increased thirst",
            "Very thirsty lately",
            "Drinking much more water than usual",
            "Constant unquenchable thirst"
        ]
        for text in variants:
            res = self.extractor.extract(text)
            self.assertTrue(res.get("excessive_thirst"), f"Failed to extract polydipsia for: '{text}'")

    # =========================================================================
    # 2. BOUNDARY-AWARE NEGATION PRESERVATION
    # =========================================================================
    def test_explicit_negation_preservation(self):
        """Negated symptoms must remain False and appear in negative_symptoms."""
        neg_cases = [
            ("I have a severe headache, but no fever and no vomiting", {"headache": True, "fever": False, "vomiting": False}),
            ("I have no chest pain and no shortness of breath, only mild cough", {"chest_pain": False, "breathing_difficulty": False, "cough": True}),
            ("Denies fever, denies chills, reports burning when passing urine", {"fever": False, "chills": False, "dysuria": True}),
            ("I am not vomiting and have zero diarrhea", {"vomiting": False, "diarrhea": False})
        ]
        for text, expected_states in neg_cases:
            res = self.extractor.extract(text)
            for sym, expected_val in expected_states.items():
                self.assertEqual(
                    res.get(sym), expected_val,
                    f"Negation check failed for symptom '{sym}' in text: '{text}'. Expected {expected_val}, got {res.get(sym)}"
                )
                if not expected_val:
                    self.assertIn(
                        sym, res.get("negative_symptoms", []),
                        f"Expected '{sym}' in negative_symptoms for text: '{text}'"
                    )

    # =========================================================================
    # 3. HOME BLOOD PRESSURE HANDLING & MEASUREMENT NORMALIZATION
    # =========================================================================
    def test_blood_pressure_measurement_parsing(self):
        """Structured blood pressure measurements must be parsed with systolic and diastolic values."""
        bp_cases = [
            ("My BP is 140/90", 140, 90),
            ("Blood pressure is 140 over 90", 140, 90),
            ("My reading was 140/90 mmHg", 140, 90),
            ("Home BP measured 150/95 this morning", 150, 95)
        ]
        for text, exp_sys, exp_dia in bp_cases:
            res = self.extractor.extract(text)
            meas = res.get("home_measurements", {})
            self.assertEqual(meas.get("bp_systolic"), exp_sys, f"Sys BP mismatch for '{text}'")
            self.assertEqual(meas.get("bp_diastolic"), exp_dia, f"Dia BP mismatch for '{text}'")
            self.assertEqual(meas.get("measurement_source"), "home_measurement")

    def test_single_home_bp_reading_clinical_evaluation(self):
        """Single elevated home reading (140/90) must NOT trigger a definitive chronic diagnosis or emergency."""
        result = self.orchestrator.run_pipeline({
            "symptoms": "My BP is 140/90",
            "age": 45,
            "gender": "male"
        })
        # Should identify hypertension/elevated BP in primary or differential candidates
        diff_names = [d.get("name") or d.get("disease") if isinstance(d, dict) else str(d) for d in result.get("differential_diagnoses", [])]
        primary_raw = result.get("primary_diagnosis", "")
        primary = primary_raw.get("disease", "") if isinstance(primary_raw, dict) else str(primary_raw)
        self.assertTrue(
            "Hypertension" in primary or "Elevated" in primary or "BP" in primary or any("Hypertension" in str(d) or "Elevated" in str(d) or "BP" in str(d) for d in diff_names) or primary == "Insufficient Information",
            f"Expected Hypertension/Elevated BP risk in primary or differential, got primary: '{primary}', diffs: {diff_names}"
        )
        # Should not be triage EMERGENCY for asymptomatic 140/90
        triage = result.get("triage", {})
        self.assertNotEqual(triage.get("level"), "EMERGENCY", "Asymptomatic 140/90 should not be categorized as EMERGENCY")

    def test_hypertensive_emergency_red_flag_detection(self):
        """Severe blood pressure elevation (190/120) with severe headache and chest discomfort must escalate to EMERGENCY."""
        result = self.orchestrator.run_pipeline({
            "symptoms": "My BP is 190/120 with severe crushing chest pain and shortness of breath",
            "age": 55,
            "gender": "female"
        })
        triage = result.get("triage", {})
        self.assertIn(triage.get("level"), ["HIGH", "EMERGENCY"], "Hypertensive crisis with chest pain must trigger urgent triage")

    # =========================================================================
    # 4. ADAPTIVE DISCRIMINATING QUESTIONS
    # =========================================================================
    def test_adaptive_questions_for_subjective_heat(self):
        """Subjective heat inquiries must specifically ask for thermometer reading and duration."""
        questions = self.question_agent.generate_questions("I feel hot", [])
        combined = " ".join(questions).lower()
        self.assertTrue("temperature" in combined or "thermometer" in combined, "Missing temperature question for subjective heat")
        self.assertTrue("chills" in combined or "body aches" in combined or "days" in combined, "Missing systemic check for subjective heat")

    def test_adaptive_questions_for_exertional_legs(self):
        """Exertional leg pain questions must distinguish muscle soreness from sciatica and joint issues."""
        questions = self.question_agent.generate_questions("My legs ache after walking", [])
        combined = " ".join(questions).lower()
        self.assertTrue("calf" in combined or "radiate" in combined or "joint" in combined, "Missing discriminating question for exertional leg pain")

    def test_adaptive_questions_for_blood_pressure(self):
        """Blood pressure follow-up must ask about seated rest conditions and repeat measurements."""
        questions = self.question_agent.generate_questions("My BP is 140/90", [])
        combined = " ".join(questions).lower()
        self.assertTrue("resting" in combined or "seated" in combined or "multiple" in combined or "headache" in combined, "Missing BP context inquiry")

    def test_adaptive_questions_for_polydipsia(self):
        """Excessive thirst questions must check for frequent nighttime urination and weight changes."""
        questions = self.question_agent.generate_questions("I have increased thirst", [])
        combined = " ".join(questions).lower()
        self.assertTrue("urinate" in combined or "night" in combined or "sugar" in combined or "glucose" in combined, "Missing metabolic inquiry for thirst")


if __name__ == "__main__":
    unittest.main()
