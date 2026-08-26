"""
Phase 3 — Clinical Differential & Reasoning Engine Test Suite.

Verifies:
1. Straightforward Presentation: Coherent symptom clusters generate evidence-supported differentials.
2. Ambiguous Presentation: Non-specific or vague complaints return INSUFFICIENT_INFORMATION without guessing.
3. Multi-Symptom Reasoning: Combined clinical syndromes are evaluated holistically.
4. Negative Findings: Condition-specific denials influence ranking and populate contradictory findings.
5. Temporal Reasoning: Onset, duration, and triggers calibrate candidate evidence scores.
6. ML vs LLM Disagreement: Evidence-based arbitration prevents blind anchoring to ML or LLM.
7. Red Flags Precedence: Emergency presentations take immediate triage precedence.
8. Vital Measurements: Single measurements guide clinical assessment without premature chronic diagnosis.
9. Contradictory Information: Preserves both conflicting statements and records reconciliation.
10. Missing Demographics: Identifies missing age/history in missing_information.
11. Multiple Plausible Conditions: Populates ranked structured differential objects with provenance.
12. Valid Inconclusive Outcome: INSUFFICIENT_INFORMATION is a valid first-class result.
"""

import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from agents.symptom_extractor import SymptomExtractor
from agents.differential_engine import DifferentialEngine, ClinicalProblemRepresentation
from agents.clinical_judge import ClinicalJudge
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase3DifferentialReasoning(unittest.TestCase):
    """Test suite for Phase 3 Clinical Differential & Reasoning Engine."""

    @classmethod
    def setUpClass(cls):
        cls.extractor = SymptomExtractor()
        cls.engine = DifferentialEngine()
        cls.judge = ClinicalJudge()
        cls.orchestrator = ClinicalOrchestrator()

    # =========================================================================
    # A. STRAIGHTFORWARD PRESENTATION
    # =========================================================================
    def test_a_straightforward_respiratory_presentation(self):
        """Coherent symptom cluster of fever, cough, and runny nose produces an evidence-backed respiratory differential."""
        text = "I have a cough, runny nose, sore throat, and mild fever for 2 days. No shortness of breath."
        extracted = self.extractor.extract(text)
        profile = {"symptoms": text, "age": 28}
        
        cpr = self.engine.build_problem_representation(extracted, text, profile)
        candidates = self.engine.generate_candidates(cpr, ml_candidates=[{"disease": "Acute Upper Respiratory Infection", "probability": 0.70}])
        ranked = self.engine.rank_differential(cpr, candidates)
        
        self.assertGreater(len(ranked), 0)
        top = ranked[0]
        self.assertIn(top["condition"], ["Acute Upper Respiratory Infection", "Common Cold", "Viral Fever"])
        self.assertGreater(top["evidence_score"], 0.40)
        self.assertIn("supporting_findings", top)
        self.assertGreater(len(top["supporting_findings"]), 0)

    # =========================================================================
    # B. AMBIGUOUS PRESENTATION
    # =========================================================================
    def test_b_ambiguous_presentation_returns_insufficient_information(self):
        """Vague complaints like 'I don't feel well' must return INSUFFICIENT_INFORMATION without guessing."""
        vague_cases = [
            "I don't feel well",
            "I feel weak and tired",
            "Not feeling well today",
            "I have some discomfort",
            "I feel tired"
        ]
        for vague_text in vague_cases:
            patient_data = {
                "age": 30,
                "gender": "female",
                "symptoms": vague_text,
                "allergies": "none",
                "conditions": "none"
            }
            res = self.orchestrator.run_pipeline(patient_data)
            self.assertTrue(
                res.get("insufficient_information"),
                f"Failed to identify insufficient information for: '{vague_text}'"
            )
            self.assertEqual(res["primary_diagnosis"]["flag"], "insufficient_information")
            self.assertIn("missing_information", res)
            self.assertGreater(len(res["missing_information"]), 0)

    # =========================================================================
    # C. MULTI-SYMPTOM PRESENTATION
    # =========================================================================
    def test_c_multi_symptom_combined_presentation(self):
        """Multi-symptom presentation 'fever + chills + body pain + headache' evaluated as acute systemic febrile syndrome."""
        text = "High fever for 2 days with shivering chills, severe body aches, and throbbing headache. No runny nose."
        patient_data = {
            "age": 32,
            "gender": "male",
            "symptoms": text,
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        primary_disease = res["primary_diagnosis"]["disease"]
        self.assertIn(primary_disease, ["Viral Fever", "Dengue Fever", "Malaria", "Normal Fever"])
        
        diff_names = [d.get("disease") or d.get("condition") for d in res["differential_diagnoses"]]
        self.assertTrue(any(f in diff_names for f in ["Viral Fever", "Dengue Fever", "Malaria", "Influenza"]))

    # =========================================================================
    # D. NEGATIVE FINDINGS INFLUENCE
    # =========================================================================
    def test_d_negative_findings_influence_differential_ranking(self):
        """Explicit denials (e.g. denying shortness of breath in chest discomfort) populate contradictory findings for severe lung/cardiac diseases."""
        text_with_denial = "I have chest discomfort over my ribs for 2 days, tender to touch, but no shortness of breath, no fever, no sweating."
        extracted = self.extractor.extract(text_with_denial)
        profile = {"symptoms": text_with_denial, "age": 35}
        
        cpr = self.engine.build_problem_representation(extracted, text_with_denial, profile)
        
        # Verify negative findings captured with provenance
        neg_findings = [f.finding for f in cpr.negative_findings]
        self.assertTrue("breathing_difficulty" in neg_findings or "fever" in neg_findings)
        
        # Costochondritis candidate should rank higher than Pneumonia
        candidates = [("Costochondritis", ["matcher"]), ("Pneumonia", ["matcher"])]
        ranked = self.engine.rank_differential(cpr, candidates)
        
        top_name = ranked[0]["condition"]
        self.assertEqual(top_name, "Costochondritis")
        
        # Pneumonia should have contradictory findings due to denied fever/dyspnea
        pneumonia_eval = next((c for c in ranked if c["condition"] == "Pneumonia"), None)
        if pneumonia_eval:
            self.assertGreater(len(pneumonia_eval["contradictory_findings"]), 0)

    # =========================================================================
    # E. TEMPORAL REASONING
    # =========================================================================
    def test_e_temporal_reasoning_duration_and_onset(self):
        """Acute short-duration illness vs prolonged duration alters candidate temporal compatibility."""
        short_duration_text = "I have a cough and mild fever for 2 days."
        extracted_short = self.extractor.extract(short_duration_text)
        cpr_short = self.engine.build_problem_representation(extracted_short, short_duration_text, {"age": 25})
        
        long_duration_text = "I have had a cough and fever developing over 35 days."
        extracted_long = self.extractor.extract(long_duration_text)
        cpr_long = self.engine.build_problem_representation(extracted_long, long_duration_text, {"age": 25})
        
        eval_short = self.engine.evaluate_candidate_evidence("Acute Upper Respiratory Infection", ["matcher"], cpr_short)
        eval_long = self.engine.evaluate_candidate_evidence("Acute Upper Respiratory Infection", ["matcher"], cpr_long)
        
        # Acute URTI fits 2 days better than 35 days
        self.assertGreater(eval_short["evidence_score"], eval_long["evidence_score"])

    # =========================================================================
    # F. ML VS LLM DISAGREEMENT (ANTI-ANCHORING)
    # =========================================================================
    def test_f_ml_vs_llm_disagreement_anti_anchoring(self):
        """When ML favors Sinus Headache but symptoms are Acute Fever + Chills, the engine does not blindly anchor to ML."""
        structured = {
            "fever": True,
            "chills": True,
            "body_pain": True,
            "headache": True,
            "runny_nose": False,
            "facial_pressure": False,
            "negative_symptoms": ["runny_nose", "facial_pressure"]
        }
        ml_candidates = [
            {"disease": "Sinus Headache", "probability": 0.85},
            {"disease": "Viral Fever", "probability": 0.15}
        ]
        groq_analysis = {"predicted_disease": "Viral Fever", "disease_probabilities": [{"disease": "Viral Fever", "probability": 0.70}]}
        gemini_analysis = {"predicted_disease": "Viral Fever", "disease_probabilities": [{"disease": "Viral Fever", "probability": 0.65}]}
        
        eval_res = self.judge.evaluate(
            structured_symptoms=structured,
            ml_candidates=ml_candidates,
            groq_analysis=groq_analysis,
            gemini_analysis=gemini_analysis,
            patient_profile={"symptoms": "High fever, chills, body pain, and headache without any sinus pressure.", "age": 30}
        )
        
        self.assertEqual(eval_res["disease"], "Viral Fever", "System must not anchor on erroneous high ML prior")
        self.assertNotEqual(eval_res["disease"], "Sinus Headache")

    # =========================================================================
    # G. RED FLAGS PRECEDENCE
    # =========================================================================
    def test_g_red_flags_precedence_over_routine_differential(self):
        """Emergency symptoms (e.g. thunderclap headache, chest pain with arm radiation, stroke signs) escalate triage immediately."""
        red_flag_cases = [
            ("Sudden thunderclap headache, worst headache of my life in seconds", "HIGH"),
            ("Crushing left chest pressure radiating to my jaw with cold sweating", "HIGH"),
            ("Slurred speech with sudden weakness on the right side of my body", "HIGH"),
            ("Swelling of lips and tongue with difficulty breathing after a bee sting", "HIGH")
        ]
        for text, expected_triage in red_flag_cases:
            patient_data = {
                "age": 55,
                "gender": "male",
                "symptoms": text,
                "allergies": "none",
                "conditions": "none"
            }
            res = self.orchestrator.run_pipeline(patient_data)
            self.assertEqual(
                res["triage"]["level"],
                expected_triage,
                f"Emergency presentation failed to trigger {expected_triage} triage: {text}"
            )
            self.assertGreater(len(res.get("red_flags", [])), 0)

    # =========================================================================
    # H. VITAL MEASUREMENTS INTEGRATION
    # =========================================================================
    def test_h_vital_measurements_single_bp_reading(self):
        """A single elevated BP reading (140/90) is evaluated as an isolated measurement needing repeat check, not definitive crisis."""
        text = "My home BP machine read 142/90 mmHg this morning. No headache, no chest pain."
        patient_data = {
            "age": 45,
            "gender": "male",
            "symptoms": text,
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        self.assertNotEqual(res["triage"]["level"], "HIGH", "Isolated Stage 1 BP without symptoms must not be an emergency crisis")
        self.assertIn("differential_diagnoses", res)

    def test_h_vital_measurements_hypertensive_crisis(self):
        """Severe BP (195/125 mmHg) with neurological symptoms immediately activates emergency triage."""
        text = "Blood pressure is 195/125 mmHg with severe blurry vision and splitting headache."
        patient_data = {
            "age": 60,
            "gender": "female",
            "symptoms": text,
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        self.assertEqual(res["triage"]["level"], "HIGH")

    # =========================================================================
    # I. CONTRADICTORY INFORMATION
    # =========================================================================
    def test_i_contradictory_information_preserves_both_and_reconciles(self):
        """Patient verbally denies fever, but reports thermometer measurement 39°C -> system detects contradiction, preserves both, and reconciles."""
        text = "I don't have a fever, but my thermometer reading is 39°C and I feel chilly."
        extracted = self.extractor.extract(text)
        profile = {"symptoms": text, "age": 29}
        
        cpr = self.engine.build_problem_representation(extracted, text, profile)
        self.assertTrue(len(cpr.contradictions_detected) > 0, "Must detect contradiction between denial and objective temperature")
        
        contra = cpr.contradictions_detected[0]
        self.assertEqual(contra["patient_reported_denial"], "fever")
        self.assertIn("39", contra["objective_measurement"])
        self.assertTrue(contra["contradiction_detected"])
        
        # ClinicalJudge evaluation must include contradictions_detected
        eval_res = self.judge.evaluate(extracted, [], None, None, profile)
        self.assertIn("contradictions_detected", eval_res)
        self.assertGreater(len(eval_res["contradictions_detected"]), 0)

    # =========================================================================
    # J. MISSING DEMOGRAPHICS
    # =========================================================================
    def test_j_missing_demographics_captured(self):
        """When patient age is omitted, missing_information explicitly tracks missing age."""
        patient_data = {
            "age": None,
            "gender": "unknown",
            "symptoms": "I have burning urination and need to pee frequently for 2 days.",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        missing_list = res.get("missing_information", [])
        self.assertTrue(
            any("age" in m.lower() for m in missing_list),
            f"Missing age was not captured in missing_information: {missing_list}"
        )

    # =========================================================================
    # K. MULTIPLE PLAUSIBLE CONDITIONS WITH STRUCTURED OBJECTS
    # =========================================================================
    def test_k_multiple_plausible_conditions_structured_object(self):
        """Differential diagnoses contain structured objects with rank, evidence score, certainty, and provenance."""
        patient_data = {
            "age": 30,
            "gender": "female",
            "symptoms": "Severe throbbing headache on the right side of my head, feeling nauseous and sensitive to light for 6 hours.",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        differentials = res["differential_diagnoses"]
        
        self.assertGreater(len(differentials), 1, "Must return multiple plausible differential candidates")
        top_cand = differentials[0]
        
        # Verify required structured fields
        self.assertIn("condition", top_cand)
        self.assertIn("disease", top_cand)
        self.assertIn("rank", top_cand)
        self.assertIn("evidence_score", top_cand)
        self.assertIn("certainty", top_cand)
        self.assertIn("supporting_findings", top_cand)
        self.assertIn("contradictory_findings", top_cand)
        self.assertIn("missing_information", top_cand)
        self.assertIn("evidence_sources", top_cand)
        self.assertIn("reasoning_summary", top_cand)
        
        self.assertEqual(top_cand["rank"], 1)
        self.assertIn(top_cand["disease"], ["Migraine", "Tension Headache"])

    # =========================================================================
    # L. NO DIAGNOSIS (INSUFFICIENT INFORMATION FIRST-CLASS OUTCOME)
    # =========================================================================
    def test_l_insufficient_information_first_class_outcome(self):
        """Explicitly tests that INSUFFICIENT_INFORMATION returns without recommending medications."""
        patient_data = {
            "age": 40,
            "gender": "male",
            "symptoms": "I feel strange today.",
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertTrue(res["insufficient_information"])
        self.assertEqual(res["primary_diagnosis"]["disease"], "Insufficient Information")
        self.assertEqual(res["primary_diagnosis"]["flag"], "insufficient_information")
        self.assertIn("missing_information", res)
        self.assertGreater(len(res["missing_information"]), 0)
        self.assertIn("follow_up_questions", res)
        self.assertGreater(len(res["follow_up_questions"]), 0)
        self.assertIn("None", res["treatment"]["recommended_drug"])


if __name__ == "__main__":
    unittest.main()
