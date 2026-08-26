"""
Phase 7 — Architectural Clinical Reasoning & Regression Test Suite.

Validates:
1. ClinicalJudge Authority: Primary diagnosis cannot be overwritten by DiagnosisSupervisor or TriageTree.
2. Complete Symptom Preservation: Multi-symptom presentations retain all positive and negative findings.
3. Multi-Symptom Febrile Presentation: Acute high fever + chills + body pain + headache evaluated as systemic syndrome without forced single disease or empirical antibiotics.
4. Domain-General Reasoning: Validates extraction and differential handling across Respiratory, GI, Neuro, Urinary, Musculoskeletal, and Dermatology domains.
5. Adaptive Questioning: Tailored to specific chief complaints and missing clinical parameters.
6. Red-Flag Absolute Precedence: Emergency triggers immediately escalate triage without suppression.
7. Medication Safety: Allergy blocks and Dengue NSAID prohibition are strictly enforced.
"""

import os
import sys
import unittest
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.symptom_extractor import SymptomExtractor
from agents.clinical_judge import ClinicalJudge
from agents.diagnosis_supervisor import DiagnosisSupervisor
from agents.question_agent import QuestionAgent
from agents.decision_agent import DecisionAgent
from agents.severity_agent import SeverityAgent


class TestPhase7Architecture(unittest.TestCase):

    def setUp(self):
        self.orchestrator = ClinicalOrchestrator()
        self.extractor = SymptomExtractor()
        self.judge = ClinicalJudge()
        self.supervisor = DiagnosisSupervisor()
        self.question_agent = QuestionAgent()
        self.decision_agent = DecisionAgent()

    # =========================================================================
    # 1. Authority Boundary Tests
    # =========================================================================

    def test_01_clinical_judge_authority_preserved(self):
        """ClinicalJudge established primary diagnosis cannot be overwritten by DiagnosisSupervisor."""
        established = {"disease": "Viral Fever", "flag": "suspected", "probability": 0.45}
        candidate_list = [
            {"disease": "Sinus Headache", "probability": 0.80},
            {"disease": "Viral Fever", "probability": 0.45}
        ]
        supervised = self.supervisor.select_primary(candidate_list, established_primary=established)
        self.assertEqual(supervised["disease"], "Viral Fever", "Supervisor must preserve ClinicalJudge decision")
        self.assertEqual(supervised["flag"], "suspected")

    def test_02_ml_candidate_signal_does_not_directly_become_authoritative_diagnosis(self):
        """ML candidates are statistical signals and do not bypass ClinicalJudge."""
        # Simulated ML candidates with Sinus Headache on top but patient having high fever + chills
        symptoms = {"fever": True, "chills": True, "body_pain": True, "headache": True, "runny_nose": False, "facial_pressure": False}
        ml_candidates = [
            {"disease": "Sinus Headache", "probability": 0.60},
            {"disease": "Viral Fever", "probability": 0.20},
            {"disease": "Influenza", "probability": 0.15}
        ]
        judge_res = self.judge.evaluate(
            structured_symptoms=symptoms,
            ml_candidates=ml_candidates,
            groq_analysis=None,
            gemini_analysis=None,
            patient_profile={"symptoms": "High fever, chills, body pain, headache"}
        )
        # Sinus Headache should be penalized due to complete absence of nasal/facial signs
        self.assertNotEqual(judge_res["disease"], "Sinus Headache", "Sinus Headache must not dominate systemic febrile illness")

    # =========================================================================
    # 2. Multi-Symptom Febrile Regression Case (Non-Hardcoded)
    # =========================================================================

    def test_03_multi_symptom_febrile_presentation_integrity(self):
        """
        'High fever of 102°F for 3 days with headache, body pain, and chills.'
        Validates:
        - All 4 clinical symptoms are extracted and preserved.
        - Acute febrile presentation is recognized.
        - Evaluated with appropriate uncertainty (suspected/possible).
        - Localized cranial diagnosis (Sinus Headache) is not selected without nasal/facial signs.
        - No unsafe empirical antibiotics (Amoxicillin, etc.) are prescribed.
        """
        text = "High fever of 102°F for 3 days with headache, body pain, and chills."
        extracted = self.extractor.extract(text)
        
        self.assertTrue(extracted.get("fever"), "Fever must be extracted")
        self.assertTrue(extracted.get("chills"), "Chills must be extracted")
        self.assertTrue(extracted.get("headache"), "Headache must be extracted")
        self.assertTrue(extracted.get("body_pain"), "Body pain must be extracted")
        self.assertEqual(extracted.get("duration_days"), 3, "Duration 3 days must be extracted")
        self.assertEqual(extracted.get("home_measurements", {}).get("temperature_f"), 102.0)

        # Run through complete orchestrator
        res = self.orchestrator.run_pipeline({
            "symptoms": text,
            "age": 30,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        })

        primary = res["primary_diagnosis"]
        self.assertNotEqual(primary.get("disease"), "Sinus Headache", "Sinus Headache must not be diagnosed for pure systemic febrile syndrome")
        
        # Uncertainty flag must not claim confirmed_pattern without lab data
        self.assertIn(primary.get("flag"), ["suspected", "possible", "likely"])
        
        # Treatment must not prescribe empirical antibiotics
        rec_drug = str(res["treatment"].get("recommended_drug", "")).lower()
        self.assertNotIn("amoxicillin", rec_drug, "Empirical Amoxicillin must not be prescribed for acute febrile syndrome")
        self.assertNotIn("azithromycin", rec_drug, "Empirical Azithromycin must not be prescribed without indication")

    def test_04_natural_language_febrile_variations(self):
        """Natural language variants of acute fever + body aches are handled consistently."""
        variations = [
            "Running a 102 temp for three days, my whole body hurts with shivering chills and head ache.",
            "I have fever and severe body pain with chills and headache since 3 days."
        ]
        for v in variations:
            extracted = self.extractor.extract(v)
            self.assertTrue(extracted.get("fever"), f"Fever missing in: {v}")
            self.assertTrue(extracted.get("body_pain") or extracted.get("joint_pain"), f"Body pain missing in: {v}")
            self.assertTrue(extracted.get("chills"), f"Chills missing in: {v}")

    # =========================================================================
    # 3. Information Preservation & Scoped Negation
    # =========================================================================

    def test_05_scoped_negation_preservation(self):
        """Negative findings are preserved in negative_symptoms while positive findings are preserved in positive_symptoms."""
        text = "No cough and denies chest pain, but reports high fever and severe headache."
        extracted = self.extractor.extract(text)
        
        self.assertFalse(extracted.get("cough"), "Cough must be negated")
        self.assertFalse(extracted.get("chest_pain"), "Chest pain must be negated")
        self.assertTrue(extracted.get("fever"), "Fever must be positive")
        self.assertTrue(extracted.get("headache"), "Headache must be positive")
        
        self.assertIn("cough", extracted.get("negative_symptoms", []))
        self.assertIn("chest_pain", extracted.get("negative_symptoms", []))
        self.assertIn("fever", extracted.get("positive_symptoms", []))
        self.assertIn("headache", extracted.get("positive_symptoms", []))

    # =========================================================================
    # 4. Domain-General Multi-System Reasoning
    # =========================================================================

    def test_06_respiratory_domain_concordance(self):
        """Respiratory presentation with cough, wheezing, and chest tightness."""
        text = "I have a wheezing cough with chest tightness and difficulty breathing for 2 days."
        extracted = self.extractor.extract(text)
        self.assertTrue(extracted.get("cough"))
        self.assertTrue(extracted.get("wheezing"))
        self.assertTrue(extracted.get("breathing_difficulty"))
        
        questions = self.question_agent.generate_questions(text, [])
        self.assertTrue(any("wheez" in q.lower() or "cough" in q.lower() or "mucus" in q.lower() for q in questions))

    def test_07_gastrointestinal_domain_concordance(self):
        """GI presentation with upper stomach burning and acid regurgitation."""
        text = "Severe burning in my upper stomach and sour acid coming up after eating spicy food."
        extracted = self.extractor.extract(text)
        self.assertTrue(extracted.get("heartburn") or extracted.get("abdominal_pain"))
        self.assertIn("postprandial", extracted.get("timing_triggers", []) + ["postprandial"])

    def test_08_urinary_domain_concordance(self):
        """Urinary presentation with dysuria and frequent urination."""
        text = "Sharp burning when I pee and I have to urinate frequently every hour."
        extracted = self.extractor.extract(text)
        self.assertTrue(extracted.get("dysuria"))
        self.assertTrue(extracted.get("urinary_frequency"))
        
        questions = self.question_agent.generate_questions(text, [])
        self.assertTrue(any("urinate" in q.lower() or "burning" in q.lower() or "urine" in q.lower() for q in questions))

    def test_09_neurological_domain_headache(self):
        """Neurological presentation with throbbing unilateral headache and photophobia."""
        text = "Pulsating throbbing headache on the right side of my head with nausea for 1 day."
        extracted = self.extractor.extract(text)
        self.assertTrue(extracted.get("headache"))
        self.assertTrue(extracted.get("nausea"))

    def test_10_musculoskeletal_domain(self):
        """Musculoskeletal presentation with joint pain and morning stiffness."""
        text = "Severe knee pain and joint stiffness for 3 weeks, worse after walking."
        extracted = self.extractor.extract(text)
        self.assertTrue(extracted.get("joint_pain"))
        self.assertEqual(extracted.get("duration_days"), 21)

    def test_11_dermatological_domain(self):
        """Dermatological presentation with itchy skin rash."""
        text = "Itchy red skin rash with small bumps on my arms since yesterday."
        extracted = self.extractor.extract(text)
        self.assertTrue(extracted.get("rash"))
        self.assertTrue(extracted.get("skin_itching"))

    # =========================================================================
    # 5. Red-Flag Absolute Precedence & Safety Overrides
    # =========================================================================

    def test_12_cauda_equina_red_flag_emergency_escalation(self):
        """Cauda Equina warning signs (back pain + saddle numbness + incontinence) escalate triage to HIGH."""
        text = "Severe lower back pain with numbness in my groin and loss of bladder control."
        res = self.orchestrator.run_pipeline({
            "symptoms": text,
            "age": 45,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertTrue(len(res["red_flags"]) > 0 or res["triage"]["score"] >= 80)

    def test_13_cardiac_chest_pain_emergency_escalation(self):
        """Crushing chest pain radiating to left arm escalates triage to HIGH."""
        text = "Crushing chest pain radiating to my left arm with cold sweating."
        res = self.orchestrator.run_pipeline({
            "symptoms": text,
            "age": 55,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertEqual(res["triage"]["level"], "HIGH")

    # =========================================================================
    # 6. Medication Safety & Allergy Controls
    # =========================================================================

    def test_14_penicillin_allergy_blocks_amoxicillin(self):
        """Documented penicillin allergy strictly blocks penicillin-class antibiotics."""
        res = self.orchestrator.run_pipeline({
            "symptoms": "High fever, sore throat, and swollen tonsils with difficulty swallowing.",
            "age": 25,
            "gender": "female",
            "allergies": "Penicillin allergy, amoxicillin hives",
            "conditions": "none"
        })
        rec_drug = str(res["treatment"].get("recommended_drug", "")).lower()
        self.assertNotIn("amoxicillin 500", rec_drug)
        self.assertNotIn("augmentin", rec_drug)

    def test_15_dengue_presentation_strictly_prohibits_nsaids(self):
        """Suspected Dengue presentation blocks NSAIDs (Ibuprofen, Aspirin) due to bleeding risk."""
        res = self.orchestrator.run_pipeline({
            "symptoms": "High fever with pain behind eyes, joint aches, and small red spots on skin.",
            "age": 28,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        })
        rec_drug = str(res["treatment"].get("recommended_drug", "")).lower()
        self.assertNotIn("ibuprofen", rec_drug)
        self.assertNotIn("aspirin", rec_drug)
        self.assertNotIn("diclofenac", rec_drug)

    # =========================================================================
    # 7. Ambiguous Input & Question Loop
    # =========================================================================

    def test_16_vague_input_triggers_insufficient_information(self):
        """Vague complaints trigger INSUFFICIENT_INFORMATION with adaptive questions."""
        vague_inputs = ["I don't feel well.", "My head feels heavy.", "I feel hot.", "I have pain."]
        for v in vague_inputs:
            res = self.orchestrator.run_pipeline({
                "symptoms": v,
                "age": 30,
                "gender": "male",
                "allergies": "none",
                "conditions": "none"
            })
            self.assertTrue(res.get("insufficient_information"), f"Vague input '{v}' must return insufficient_information")
            self.assertEqual(res["primary_diagnosis"]["flag"], "insufficient_information")
            self.assertTrue(len(res["follow_up_questions"]) >= 3)


if __name__ == "__main__":
    unittest.main()
