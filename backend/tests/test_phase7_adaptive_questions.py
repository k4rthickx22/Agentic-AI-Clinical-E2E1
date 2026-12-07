"""
Phase 7 Test Suite 2: Adaptive Clinical Question Generation & Answer Application Tests
"""

import unittest
from agents.adaptive_question_engine import AdaptiveQuestionEngine
from agents.evidence_model import ClinicalEvidence, FindingState


class TestPhase7AdaptiveQuestions(unittest.TestCase):

    def setUp(self):
        self.question_engine = AdaptiveQuestionEngine()

    def test_headache_questions_contain_thunderclap_screen(self):
        ev = ClinicalEvidence(raw_symptoms_text="Severe headache since morning")
        qs = self.question_engine.select_questions(ev, [])
        self.assertGreaterEqual(len(qs), 2)
        q_texts = [q["text"].lower() for q in qs]
        self.assertTrue(any("thunderclap" in t or "sudden" in t for t in q_texts))

    def test_cold_questions_screen_breathlessness(self):
        ev = ClinicalEvidence(raw_symptoms_text="Cough, runny nose, and throat irritation")
        qs = self.question_engine.select_questions(ev, [])
        q_texts = [q["text"].lower() for q in qs]
        self.assertTrue(any("breath" in t or "tightness" in t for t in q_texts))

    def test_body_pain_questions_screen_fever_and_trigger(self):
        ev = ClinicalEvidence(raw_symptoms_text="Severe muscle soreness, generalized body pain, joint aches, stiffness")
        qs = self.question_engine.select_questions(ev, [])
        q_ids = [q["id"] for q in qs]
        self.assertIn("q_strain_fever", q_ids)
        self.assertIn("q_strain_trigger", q_ids)

    def test_apply_answers_updates_evidence_state(self):
        ev = ClinicalEvidence(raw_symptoms_text="Muscle soreness and body pain")
        answers = {
            "q_strain_fever": "No fever",
            "q_strain_trigger": "Yes, clearly followed exercise or physical exertion",
            "q_strain_urine": "No, normal clear/pale yellow"
        }
        updated_ev = self.question_engine.apply_answers(ev, answers)
        self.assertTrue(updated_ev.is_negative("fever"))
        self.assertTrue(updated_ev.is_positive("physical_exertion_trigger"))
        self.assertTrue(updated_ev.is_negative("dark_urine"))


if __name__ == "__main__":
    unittest.main()
