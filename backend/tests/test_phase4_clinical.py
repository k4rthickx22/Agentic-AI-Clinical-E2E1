"""
Phase 4 Automated Test Suite — Hybrid Clinical AI Reasoning & Regression Suite.

Validates:
1. Negation Handling in SymptomExtractor
2. Multi-Signal Insufficient Information in ClinicalJudge & ClinicalOrchestrator
3. Certainty Tiers (suspected, likely, possible, confirmed_pattern)
4. Deterministic Safety Normalization (case-insensitive alias matching)
5. Evidence-Based Antibiotic Stewardship (DecisionAgent)
6. Complete Phase 1-3 Regression Verification
"""

import sys
import os
import json
import unittest

# Ensure backend root in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.symptom_extractor import SymptomExtractor
from agents.clinical_judge import ClinicalJudge
from agents.safety_agent import SafetyAgent
from agents.decision_agent import DecisionAgent
from agents.risk_agent import RiskAgent
from agents.contraindication_agent import ContraindicationAgent
from agents.severity_agent import SeverityAgent
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase4ClinicalReasoning(unittest.TestCase):

    # ─── 1. Negation Tests ───────────────────────────────────────────────────

    def test_negation_extraction_rules(self):
        extractor = SymptomExtractor()
        text = "I do not have fever, no vomiting, but I have a severe cough and runny nose. Denies chest pain."
        extracted = extractor.extract(text)
        
        self.assertFalse(extracted["fever"], "Fever should be False due to 'do not have fever'")
        self.assertFalse(extracted["vomiting"], "Vomiting should be False due to 'no vomiting'")
        self.assertFalse(extracted["chest_pain"], "Chest pain should be False due to 'denies chest pain'")
        self.assertTrue(extracted["cough"], "Cough should be True")
        self.assertTrue(extracted["runny_nose"], "Runny nose should be True")
        self.assertIn("fever", extracted.get("negative_symptoms", []))
        self.assertIn("cough", extracted.get("positive_symptoms", []))

    def test_negation_shortness_of_breath(self):
        extractor = SymptomExtractor()
        text = "Mild headache since yesterday, without shortness of breath and zero nausea."
        extracted = extractor.extract(text)
        
        self.assertTrue(extracted["headache"])
        self.assertFalse(extracted["breathing_difficulty"])
        self.assertFalse(extracted["nausea"])

    # ─── 2. Multi-Signal Insufficient Information Tests ─────────────────────

    def test_insufficient_information_vague_input(self):
        judge = ClinicalJudge()
        extractor = SymptomExtractor()
        
        vague_text = "I feel tired"
        extracted = extractor.extract(vague_text)
        
        result = judge.evaluate(
            structured_symptoms=extracted,
            ml_candidates=[{"disease": "Anemia", "probability": 0.28}],
            groq_analysis=None,
            gemini_analysis=None,
            patient_profile={"symptoms": vague_text}
        )
        
        self.assertTrue(result["insufficient_information"])
        self.assertEqual(result["flag"], "insufficient_information")
        self.assertEqual(result["diagnostic_confidence"], "uncertain")
        self.assertGreater(len(result["missing_information"]), 0)

    def test_orchestrator_insufficient_information_handling(self):
        orchestrator = ClinicalOrchestrator()
        patient_data = {
            "age": 30,
            "gender": "male",
            "symptoms": "okay",
            "allergies": "none",
            "conditions": "none"
        }
        result = orchestrator.run_pipeline(patient_data)
        
        self.assertTrue(result["insufficient_information"])
        self.assertEqual(result["primary_diagnosis"]["disease"], "Insufficient Information")
        self.assertTrue("None" in result["treatment"]["recommended_drug"] or "withheld" in str(result["treatment"]).lower())
        self.assertEqual(result["confidence"]["diagnostic_confidence"], "uncertain")

    # ─── 3. Certainty Tiers Tests ───────────────────────────────────────────

    def test_certainty_tier_suspected_for_high_risk_infection(self):
        judge = ClinicalJudge()
        extracted = {"fever": True, "rash": True, "joint_pain": True, "duration_days": 3}
        
        result = judge.evaluate(
            structured_symptoms=extracted,
            ml_candidates=[{"disease": "Dengue Fever", "probability": 0.82}],
            groq_analysis={"predicted_disease": "Dengue Fever"},
            gemini_analysis={"predicted_disease": "Dengue Fever"},
            patient_profile={"symptoms": "High fever, body rash, and severe joint pain for 3 days"}
        )
        
        # Infectious high-risk diseases must be 'suspected' on symptoms alone, never confirmed
        self.assertEqual(result["flag"], "suspected")
        self.assertEqual(result["disease"], "Dengue Fever")

    def test_certainty_tier_confirmed_pattern_only_with_lab(self):
        judge = ClinicalJudge()
        extracted = {"fever": True, "duration_days": 4}
        
        result = judge.evaluate(
            structured_symptoms=extracted,
            ml_candidates=[{"disease": "Dengue Fever", "probability": 0.88}],
            groq_analysis={"predicted_disease": "Dengue Fever"},
            gemini_analysis={"predicted_disease": "Dengue Fever"},
            patient_profile={"symptoms": "Fever for 4 days. Blood test showed NS1 positive for dengue."}
        )
        
        self.assertEqual(result["flag"], "confirmed_pattern")
        self.assertEqual(result["diagnostic_confidence"], "high")

    # ─── 4. Deterministic Safety Rule Normalization Tests ───────────────────

    def test_safety_agent_alias_normalization(self):
        safety = SafetyAgent()
        # Non-cardinal presentation for Dengue (no rash/bleeding/joint_pain/retro_orbital)
        profile_dengue = {
            "structured_symptoms": {"fever": True, "cough": True}
        }
        diag1 = {"disease": "dengue", "flag": "likely"}
        res1 = safety.filter_diagnosis(profile_dengue, diag1)
        self.assertEqual(res1["disease"], "Normal Fever")
        self.assertEqual(res1["flag"], "downgraded_safety_rule")

        # Non-cardinal presentation for Typhoid (isolated fever without abdominal_pain/headache/fatigue)
        profile_typhoid = {
            "structured_symptoms": {"fever": True}
        }
        diag2 = {"disease": "Typhoid", "flag": "likely"}
        res2 = safety.filter_diagnosis(profile_typhoid, diag2)
        self.assertEqual(res2["disease"], "Normal Fever")
        self.assertEqual(res2["flag"], "downgraded_safety_rule")

    # ─── 5. Evidence-Based Antibiotic Stewardship Tests ─────────────────────

    def test_antibiotic_stewardship_viral_bronchitis(self):
        decision_agent = DecisionAgent()
        profile = {
            "predicted_disease": "Acute Bronchitis",
            "symptoms": "Cough with clear phlegm for 3 days",
            "age": 28,
            "allergies": "none",
            "conditions": "none"
        }
        decision = decision_agent.make_decision(profile, [])
        drug = decision["recommended_drug"].lower()
        
        self.assertNotIn("amoxicillin", drug, f"Amoxicillin should not be prescribed for acute viral bronchitis. Got: {drug}")
        self.assertNotIn("azithromycin", drug, f"Azithromycin should not be prescribed for acute viral bronchitis. Got: {drug}")

    def test_antibiotic_stewardship_common_cold(self):
        decision_agent = DecisionAgent()
        profile = {
            "predicted_disease": "Common Cold",
            "symptoms": "Sneezing, runny nose, scratchy throat",
            "age": 22,
            "allergies": "none",
            "conditions": "none"
        }
        decision = decision_agent.make_decision(profile, [])
        drug = decision["recommended_drug"].lower()
        
        self.assertNotIn("amoxicillin", drug)
        self.assertNotIn("ciprofloxacin", drug)

    # ─── 6. Phase 1–3 Regression Suite ──────────────────────────────────────

    def test_regression_risk_agent_none_age(self):
        risk_agent = RiskAgent()
        profile = {"age": None, "allergies": "none", "conditions": "none"}
        drugs = [{"drug_name": "Paracetamol 500mg", "min_age": 12, "max_age": 99, "allergy": "None"}]
        ranked = risk_agent.calculate_risk(profile, drugs)
        self.assertEqual(len(ranked), 1, "None age must not raise TypeError")

    def test_regression_contraindication_empty_drug(self):
        contra = ContraindicationAgent()
        profile = {"allergies": "penicillin", "age": 30, "conditions": "none"}
        final_decision = {"recommended_drug": "", "predicted_disease": "Common Cold"}
        severity = {"level": "LOW", "score": 10}
        res = contra.evaluate(profile, final_decision, severity)
        self.assertIn("safety_level", res, "Empty drug name must not raise IndexError")

    def test_regression_severity_chest_pain_precision(self):
        severity_agent = SeverityAgent()
        
        # Phrase with non-cardiac context containing 'chest'
        non_cardiac_profile = {
            "structured_symptoms": {"chest_pain": False},
            "symptoms": "I spilled warm soup on my chest and have mild cough"
        }
        res_non_cardiac = severity_agent.detect_severity(non_cardiac_profile)
        self.assertEqual(res_non_cardiac["level"], "LOW")
        
        # Specific clinical chest pain phrase
        cardiac_profile = {
            "structured_symptoms": {"chest_pain": True},
            "symptoms": "Heavy chest pressure and shortness of breath"
        }
        res_cardiac = severity_agent.detect_severity(cardiac_profile)
        self.assertGreaterEqual(res_cardiac["score"], 35)

    def test_regression_treatments_json_integrity(self):
        treatments_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "treatments.json")
        with open(treatments_path, encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertGreaterEqual(len(data), 50, f"Expected at least 50 disease entries, got {len(data)}")
        
        # Validate no dangerous OCR duration values in UTF-8 text
        full_text = json.dumps(data, ensure_ascii=False)
        self.assertNotIn("35 days", full_text, "Dangerous 35 days bed rest found in treatments.json")
        self.assertNotIn("57 days", full_text, "Dangerous 57 days bed rest found in treatments.json")
        
        # Validate Influenza ICD-11 preserved
        self.assertEqual(data["Influenza"]["icd11_code"], "1E30")


if __name__ == "__main__":
    unittest.main()
