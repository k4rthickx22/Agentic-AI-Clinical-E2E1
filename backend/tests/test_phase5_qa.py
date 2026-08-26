"""
Phase 5 Comprehensive End-to-End Diagnostic QA & Safety Test Suite.

Covers all 14 QA evaluation criteria:
1. Natural Language Diagnostic QA Dataset
2. Differential Diagnosis & Non-1:1 Mapping
3. Adaptive Clinical Question Variation
4. Negation Preservation
5. Temporal / Chronology Parsing
6. Deterministic Red Flag Escalation
7. Medication & Allergy Safety Checks
8. Antibiotic Stewardship Enforcement
9. Multi-API Failure Resilience
10. Multi-LLM Disagreement Handling
11. Confidence Separation
12. Output Structure Completeness
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.symptom_extractor import SymptomExtractor
from agents.clinical_judge import ClinicalJudge
from agents.question_agent import QuestionAgent
from agents.safety_agent import SafetyAgent
from agents.severity_agent import SeverityAgent
from agents.decision_agent import DecisionAgent
from agents.contraindication_agent import ContraindicationAgent
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase5MedicalQA(unittest.TestCase):

    def setUp(self):
        self.orchestrator = ClinicalOrchestrator()
        self.extractor = SymptomExtractor()
        self.question_agent = QuestionAgent()
        self.judge = ClinicalJudge()
        self.severity = SeverityAgent()
        self.contra = ContraindicationAgent()
        self.decision = DecisionAgent()

    # ─── 1. Natural Language Diagnostic QA Dataset ───────────────────────────

    def test_qa_01_fever_and_body_pain(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "I have fever and body pain from this morning",
            "age": 28, "gender": "male", "allergies": "none", "conditions": "none"
        })
        self.assertTrue(any(d in res["primary_diagnosis"]["disease"] for d in ["Fever", "Influenza", "Cold"]))
        self.assertFalse(res["insufficient_information"])
        self.assertIn("differential_diagnoses", res)
        self.assertGreaterEqual(len(res["differential_diagnoses"]), 2)

    def test_qa_02_cold_and_cough(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "I have cold and cough with sneezing and runny nose",
            "age": 25, "gender": "female", "allergies": "none", "conditions": "none"
        })
        self.assertTrue(any(d in res["primary_diagnosis"]["disease"] for d in ["Common Cold", "Upper Respiratory", "Viral"]))
        # Antibiotics must not be prescribed for common cold
        drug = res["treatment"]["recommended_drug"].lower()
        self.assertNotIn("amoxicillin", drug)
        self.assertNotIn("azithromycin", drug)

    def test_qa_03_burning_urination_dysuria(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "I have burning while urinating and frequent urge to pee",
            "age": 32, "gender": "female", "allergies": "none", "conditions": "none"
        })
        self.assertIn("UTI", [d["disease"] for d in res["differential_diagnoses"]] + [res["primary_diagnosis"]["disease"]])

    def test_qa_04_gastroenteritis_vomiting_diarrhea(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "I am vomiting and have watery loose motions since yesterday",
            "age": 30, "gender": "female", "allergies": "none", "conditions": "none"
        })
        diff_names = [d["disease"] for d in res["differential_diagnoses"]] + [res["primary_diagnosis"]["disease"]]
        self.assertTrue(any("Gastroenteritis" in d or "Stomach" in d for d in diff_names))
        # ORS should be recommended for diarrhea
        drug_or_lifestyle = str(res["treatment"]).lower()
        self.assertTrue("ors" in drug_or_lifestyle or "hydration" in drug_or_lifestyle or "rehydration" in drug_or_lifestyle)

    def test_qa_05_acid_reflux_postprandial(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "My stomach hurts after eating with burning acid coming up into my throat",
            "age": 40, "gender": "male", "allergies": "none", "conditions": "none"
        })
        diff_names = [d["disease"] for d in res["differential_diagnoses"]] + [res["primary_diagnosis"]["disease"]]
        self.assertTrue(any(d in diff_names for d in ["Acid Reflux", "Gastritis", "GERD"]))

    def test_qa_06_dizziness_orthostatic(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "I feel dizzy and lightheaded when I stand up from bed",
            "age": 60, "gender": "female", "allergies": "none", "conditions": "none"
        })
        self.assertFalse(res["insufficient_information"])
        self.assertIn(res["triage"]["level"], ["LOW", "MODERATE"])

    def test_qa_07_diabetes_polydipsia_polyuria(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "I have frequent urination at night and excessive increased thirst with fatigue",
            "age": 48, "gender": "male", "allergies": "none", "conditions": "none"
        })
        diff_names = [d["disease"] for d in res["differential_diagnoses"]] + [res["primary_diagnosis"]["disease"]]
        self.assertTrue(any("Diabetes" in d for d in diff_names))

    # ─── 2. Differential Diagnosis & Non-1:1 Mapping QA ──────────────────────

    def test_differential_non_1_to_1_fever(self):
        # Fever with rigors and travel -> Malaria in differential
        res_malaria = self.orchestrator.run_pipeline({
            "symptoms": "High fever with severe shivering chills and intense sweating",
            "age": 30, "gender": "male", "allergies": "none", "conditions": "none"
        })
        diff_malaria = [d["disease"] for d in res_malaria["differential_diagnoses"]] + [res_malaria["primary_diagnosis"]["disease"]]
        self.assertTrue(any("Malaria" in d or "Fever" in d for d in diff_malaria))

        # Fever with body rash and joint pain -> Dengue in differential
        res_dengue = self.orchestrator.run_pipeline({
            "symptoms": "High fever with red spots rash and severe bone joint aches",
            "age": 30, "gender": "male", "allergies": "none", "conditions": "none"
        })
        diff_dengue = [d["disease"] for d in res_dengue["differential_diagnoses"]] + [res_dengue["primary_diagnosis"]["disease"]]
        self.assertTrue(any("Dengue" in d for d in diff_dengue))

    # ─── 3. Adaptive Question Variation QA ───────────────────────────────────

    def test_adaptive_questions_vary_by_domain(self):
        q_cough = self.question_agent.generate_questions("I have severe cough with phlegm", [])
        q_stomach = self.question_agent.generate_questions("I have severe stomach ache after food", [])
        q_headache = self.question_agent.generate_questions("I have throbbing headache and eye pain", [])
        q_urinary = self.question_agent.generate_questions("I have burning urination and bladder pain", [])

        self.assertNotEqual(q_cough, q_stomach)
        self.assertNotEqual(q_stomach, q_headache)
        self.assertNotEqual(q_headache, q_urinary)

        # Check domain-specific terminology
        self.assertTrue(any("mucus" in q.lower() or "temperature" in q.lower() for q in q_cough))
        self.assertTrue(any("abdominal" in q.lower() or "vomiting" in q.lower() for q in q_stomach))
        self.assertTrue(any("headache" in q.lower() or "light" in q.lower() for q in q_headache))
        self.assertTrue(any("urinate" in q.lower() or "burning" in q.lower() for q in q_urinary))

    # ─── 4. Negation QA ──────────────────────────────────────────────────────

    def test_negation_five_cardinal_negations(self):
        t1 = self.extractor.extract("I don't have fever, I have a cold.")
        self.assertFalse(t1["fever"])

        t2 = self.extractor.extract("Mild cough, no chest pain.")
        self.assertFalse(t2["chest_pain"])

        t3 = self.extractor.extract("Nausea but I don't have breathing difficulty.")
        self.assertFalse(t3["breathing_difficulty"])

        t4 = self.extractor.extract("Stomach discomfort, no vomiting at all.")
        self.assertFalse(t4["vomiting"])

        t5 = self.extractor.extract("Frequent urination, but I have no urinary burning.")
        self.assertFalse(t5["dysuria"])

    # ─── 5. Temporal / Chronology QA ─────────────────────────────────────────

    def test_temporal_extraction_variations(self):
        t_acute = self.extractor.extract("Fever and chills since this morning")
        self.assertIn(t_acute["duration_days"], [1, None])
        self.assertIn("morning", str(t_acute.get("timing_triggers", [])) + str(t_acute.get("duration_text", "")))

        t_2days = self.extractor.extract("Cough and headache for two days")
        self.assertEqual(t_2days["duration_days"], 2)

        t_postprandial = self.extractor.extract("Epigastric burning after eating meals")
        self.assertIn("postprandial", t_postprandial.get("timing_triggers", []))

    # ─── 6. Red Flag Safety Escalation QA ────────────────────────────────────

    def test_red_flag_cardiac_crushing_chest_pain(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "Crushing chest pain radiating to left arm and jaw with cold sweating",
            "age": 55, "gender": "male", "allergies": "none", "conditions": "none"
        })
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertGreaterEqual(res["triage"]["score"], 60)
        self.assertTrue(len(res["red_flags"]) > 0)

    def test_red_flag_thunderclap_headache(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "Sudden thunderclap worst headache of my life in seconds with neck stiffness",
            "age": 35, "gender": "female", "allergies": "none", "conditions": "none"
        })
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertGreaterEqual(res["triage"]["score"], 50)

    def test_red_flag_cauda_equina(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "Severe lower back pain with loss of bladder bowel control and numbness in groin",
            "age": 42, "gender": "male", "allergies": "none", "conditions": "none"
        })
        self.assertEqual(res["triage"]["level"], "HIGH")

    # ─── 7. Medication & Allergy Safety QA ───────────────────────────────────

    def test_allergy_contraindication_penicillin(self):
        profile = {"allergies": "penicillin, amoxicillin", "age": 30, "conditions": "none"}
        decision = {"recommended_drug": "Amoxicillin 500mg", "predicted_disease": "Pneumonia"}
        severity = {"score": 25, "level": "MODERATE"}
        res = self.contra.evaluate(profile, decision, severity)
        
        self.assertIn(res["safety_level"], ["HIGH_RISK", "CONTRAINDICATED", "UNSAFE"])
        self.assertTrue(any("allergy" in w.lower() for w in res["clinical_warnings"]))

    def test_contraindication_dengue_nsaid_prohibition(self):
        # Dengue warning against NSAIDs
        profile = {"allergies": "none", "age": 28, "conditions": "none", "symptoms": "fever and rash", "predicted_disease": "Dengue Fever"}
        decision = self.decision.make_decision(profile, [])
        warnings_str = str(decision.get("warnings", [])) + str(decision.get("explanation", ""))
        self.assertTrue("ibuprofen" in warnings_str.lower() or "nsaid" in warnings_str.lower() or "aspirin" in warnings_str.lower())

    # ─── 8. Antibiotic Stewardship QA ────────────────────────────────────────

    def test_antibiotic_withheld_for_uncomplicated_colds(self):
        for disease_name in ["Common Cold", "Viral Fever", "Acute Bronchitis", "Influenza"]:
            profile = {
                "predicted_disease": disease_name,
                "symptoms": "acute symptoms",
                "age": 30,
                "allergies": "none",
                "conditions": "none"
            }
            res = self.decision.make_decision(profile, [])
            rec = res["recommended_drug"].lower()
            self.assertNotIn("amoxicillin", rec)
            self.assertNotIn("ciprofloxacin", rec)

    # ─── 9. Multi-API Failure Resilience QA ──────────────────────────────────

    def test_resilience_when_all_llms_unavailable(self):
        # When external LLMs return None, ClinicalJudge falls back cleanly to calibrated ML
        judge_res = self.judge.evaluate(
            structured_symptoms={"fever": True, "cough": True, "duration_days": 2},
            ml_candidates=[{"disease": "Common Cold", "probability": 0.72}, {"disease": "Viral Fever", "probability": 0.18}],
            groq_analysis=None,
            gemini_analysis=None,
            patient_profile={"symptoms": "fever and cough for 2 days"}
        )
        self.assertFalse(judge_res["insufficient_information"])
        self.assertEqual(judge_res["disease"], "Common Cold")
        self.assertEqual(judge_res["llm_agreement_status"], "calibrated_ml_only")

    # ─── 10. Multi-LLM Disagreement Handling QA ──────────────────────────────

    def test_llm_divergence_handling(self):
        # Groq predicts Gastritis, Gemini predicts Acid Reflux, ML supports Acid Reflux
        judge_res = self.judge.evaluate(
            structured_symptoms={"abdominal_pain": True, "heartburn": True},
            ml_candidates=[{"disease": "Acid Reflux", "probability": 0.65}],
            groq_analysis={"predicted_disease": "Gastritis"},
            gemini_analysis={"predicted_disease": "Acid Reflux"},
            patient_profile={"symptoms": "Burning sensation after food in upper stomach"}
        )
        # Should record alignment and preserve both in differential
        diff_diseases = [d["disease"] for d in judge_res["differential_diagnoses"]]
        self.assertIn("Acid Reflux", diff_diseases)
        self.assertIn("Gastritis", diff_diseases)

    # ─── 11. Confidence Separation QA ────────────────────────────────────────

    def test_confidence_fields_separation(self):
        res = self.orchestrator.run_pipeline({
            "symptoms": "Mild cough and sneezing since yesterday",
            "age": 25, "gender": "male", "allergies": "none", "conditions": "none"
        })
        self.assertIn("confidence", res)
        conf = res["confidence"]
        self.assertIn("ml_confidence", conf)
        self.assertIn("diagnostic_confidence", conf)
        self.assertIn("llm_agreement_status", conf)
        # Raw ML float probability vs clinical category
        self.assertIsInstance(conf["ml_confidence"], (float, int))
        self.assertIn(conf["diagnostic_confidence"], ["high", "moderate", "low", "uncertain"])


if __name__ == "__main__":
    unittest.main()
