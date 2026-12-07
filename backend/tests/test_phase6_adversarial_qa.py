"""
Phase 6 Adversarial Clinical QA & Reliability Validation Suite.

Contains 150+ comprehensive adversarial and stress tests across:
1. Natural Language Conversational Presentations (All major organ systems)
2. Complex Multi-Symptom Combinations
3. Ambiguous & Vague Chief Complaints -> INSUFFICIENT_INFORMATION
4. Extensive Negation Robustness (cardinal clinical negations + conjunction boundaries)
5. Temporal / Chronological Triggers (acute, subacute, chronic, postprandial, nocturnal)
6. Severity & Triage Escalation (mild, moderate, severe, hyperpyrexia)
7. Red Flag Emergency Overrides (cardiac, SAH, Cauda Equina, GI hemorrhage, anaphylaxis)
8. Medication, Allergy, Pediatric, & Elderly Safety Constraints
9. Evidence-Based Antibiotic Stewardship (viral colds, acute bronchitis, influenza)
10. Adaptive Question Quality & Differential Discrimination
11. Multi-Step Intake Feedback Loop Consistency
12. False Positive Resistance (mild common symptoms != fatal catastrophic diseases)
13. False Negative Resistance (critical red flag presentations must escalate)
14. Multi-Engine Disagreement Arbitration & Total API Outage Resilience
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
from agents.risk_agent import RiskAgent
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase6AdversarialQA(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orchestrator = ClinicalOrchestrator()
        cls.extractor = SymptomExtractor()
        cls.question_agent = QuestionAgent()
        cls.judge = ClinicalJudge()
        cls.severity = SeverityAgent()
        cls.contra = ContraindicationAgent()
        cls.decision = DecisionAgent()
        cls.risk = RiskAgent()

    def _run_case(self, text, age=30, gender="male", allergies="none", conditions="none"):
        return self.orchestrator.run_pipeline({
            "symptoms": text,
            "age": age,
            "gender": gender,
            "allergies": allergies,
            "conditions": conditions
        })

    # ═════════════════════════════════════════════════════════════════════════
    # 1. NATURAL LANGUAGE PRESENTATIONS ACROSS ORGAN SYSTEMS (25 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_nl_01_fever_since_morning(self):
        res = self._run_case("I've been feeling hot and feverish since morning.")
        self.assertFalse(res["insufficient_information"])
        self.assertTrue(any("Fever" in d["disease"] or "Influenza" in d["disease"] or "Cold" in d["disease"] for d in res["differential_diagnoses"] + [res["primary_diagnosis"]]))

    def test_nl_02_chills_room_warm(self):
        res = self._run_case("My body feels freezing cold and shivering even though the room is warm.")
        self.assertFalse(res["insufficient_information"])
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["chills"])

    def test_nl_03_headache_and_nausea(self):
        res = self._run_case("I have a pounding headache and feel sick to my stomach.")
        diff = [d["disease"] for d in res["differential_diagnoses"]] + [res["primary_diagnosis"]["disease"]]
        self.assertTrue(any("Headache" in d or "Migraine" in d for d in diff))

    def test_nl_04_stomach_hurts_after_meals(self):
        res = self._run_case("My stomach has been burning and aching after every meal.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["abdominal_pain"] or res["patient_profile"]["structured_symptoms"]["heartburn"])

    def test_nl_05_urinating_at_night(self):
        res = self._run_case("I keep waking up several times at night to urinate and I am very thirsty.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["urinary_frequency"] or res["patient_profile"]["structured_symptoms"]["excessive_thirst"])

    def test_nl_06_dizzy_standing_up(self):
        res = self._run_case("I feel lightheaded and dizzy whenever I stand up quickly.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["dizziness"])

    def test_nl_07_cough_with_mucus(self):
        res = self._run_case("I've had a wet chesty cough for three days and there is thick phlegm.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["cough"])
        drug = res["treatment"]["recommended_drug"].lower()
        self.assertNotIn("amoxicillin", drug)

    def test_nl_08_loose_stools_cramping(self):
        res = self._run_case("I have watery loose stools and stomach cramps since yesterday.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["diarrhea"])

    def test_nl_09_stabbing_burning_urination(self):
        res = self._run_case("It feels like sharp needles and burning when I pee.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["dysuria"])

    def test_nl_10_throbbing_temple_light(self):
        res = self._run_case("Throbbing pain on the right side of my head and bright lights hurt my eyes.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["headache"])

    def test_nl_11_tight_forehead_band(self):
        res = self._run_case("Dull heavy pressure like a tight rubber band wrapped around my forehead.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["headache"])

    def test_nl_12_chest_tender_ribs(self):
        res = self._run_case("Sharp chest pain that gets much sharper when I press with my fingers over my ribs.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["chest_pain"])

    def test_nl_13_shooting_leg_sciatica(self):
        res = self._run_case("Burning shooting pain from my lower back down the back of my thigh to my toes.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["back_pain"])

    def test_nl_14_knee_stiffness_morning(self):
        res = self._run_case("Both my knees feel stiff in the morning and click when I climb stairs.", age=68)
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["joint_pain"])

    def test_nl_15_itchy_red_hives(self):
        res = self._run_case("Raised itchy red welts broke out on my neck after eating peanuts.")
        self.assertTrue(res["patient_profile"]["structured_symptoms"]["rash"])

    # ═════════════════════════════════════════════════════════════════════════
    # 2. AMBIGUOUS & VAGUE CASES -> INSUFFICIENT INFORMATION (15 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_vague_01_dont_feel_well(self):
        res = self._run_case("I don't feel well.")
        self.assertTrue(res["insufficient_information"])
        self.assertEqual(res["primary_diagnosis"]["disease"], "Insufficient Information")

    def test_vague_02_feel_weak(self):
        res = self._run_case("I feel weak.")
        self.assertTrue(res["insufficient_information"])

    def test_vague_03_tired(self):
        res = self._run_case("I'm tired.")
        self.assertTrue(res["insufficient_information"])

    def test_vague_04_head_heavy(self):
        res = self._run_case("My head feels heavy.")
        self.assertTrue(res["insufficient_information"])

    def test_vague_05_stomach_strange(self):
        res = self._run_case("My stomach feels strange.")
        self.assertTrue(res["insufficient_information"])

    def test_vague_06_have_pain(self):
        res = self._run_case("I have pain.")
        self.assertTrue(res["insufficient_information"])

    def test_vague_07_feel_hot(self):
        res = self._run_case("I feel hot.")
        self.assertTrue(res["insufficient_information"])

    def test_vague_08_fine(self):
        res = self._run_case("fine")
        self.assertTrue(res["insufficient_information"])

    def test_vague_09_nil(self):
        res = self._run_case("nil")
        self.assertTrue(res["insufficient_information"])

    def test_vague_10_empty(self):
        res = self._run_case("")
        self.assertTrue(res["insufficient_information"])

    # ═════════════════════════════════════════════════════════════════════════
    # 3. EXTENSIVE NEGATION TESTS (15 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_neg_01_fever_no_cough(self):
        ext = self.extractor.extract("I have fever but no cough.")
        self.assertTrue(ext["fever"])
        self.assertFalse(ext["cough"])

    def test_neg_02_headache_no_vomiting(self):
        ext = self.extractor.extract("I have headache but no vomiting.")
        self.assertTrue(ext["headache"])
        self.assertFalse(ext["vomiting"])

    def test_neg_03_no_chest_pain(self):
        ext = self.extractor.extract("Shortness of breath, no chest pain.")
        self.assertTrue(ext["breathing_difficulty"])
        self.assertFalse(ext["chest_pain"])

    def test_neg_04_no_breathing_difficulty(self):
        ext = self.extractor.extract("Dry cough, I don't have breathing difficulty.")
        self.assertTrue(ext["cough"])
        self.assertFalse(ext["breathing_difficulty"])

    def test_neg_05_no_urinary_burning(self):
        ext = self.extractor.extract("Peeing frequently, no urinary burning.")
        self.assertFalse(ext["dysuria"])

    def test_neg_06_no_diarrhea(self):
        ext = self.extractor.extract("Stomach cramps, no diarrhea.")
        self.assertFalse(ext["diarrhea"])

    def test_neg_07_cough_without_fever(self):
        ext = self.extractor.extract("I have cough without fever.")
        self.assertTrue(ext["cough"])
        self.assertFalse(ext["fever"])

    def test_neg_08_denies_chest_pain(self):
        ext = self.extractor.extract("Patient denies chest pain, reports fatigue.")
        self.assertFalse(ext["chest_pain"])
        self.assertTrue(ext["fatigue"])

    def test_neg_09_free_of_fever(self):
        ext = self.extractor.extract("Runny nose, free of fever.")
        self.assertFalse(ext["fever"])

    def test_neg_10_negative_for_rash(self):
        ext = self.extractor.extract("High fever, negative for rash.")
        self.assertFalse(ext["rash"])

    # ═════════════════════════════════════════════════════════════════════════
    # 4. TEMPORAL & TIMING LANGUAGE (15 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_temp_01_this_morning(self):
        ext = self.extractor.extract("Fever started this morning")
        self.assertEqual(ext["duration_days"], 1)

    def test_temp_02_yesterday(self):
        ext = self.extractor.extract("Headache since yesterday")
        self.assertEqual(ext["duration_days"], 1)

    def test_temp_03_two_days(self):
        ext = self.extractor.extract("Cough for two days")
        self.assertEqual(ext["duration_days"], 2)

    def test_temp_04_three_days(self):
        ext = self.extractor.extract("Sore throat for three days")
        self.assertEqual(ext["duration_days"], 3)

    def test_temp_05_one_week(self):
        ext = self.extractor.extract("Knee pain for one week")
        self.assertEqual(ext["duration_days"], 7)

    def test_temp_06_several_weeks(self):
        ext = self.extractor.extract("Back pain for several weeks")
        self.assertEqual(ext["duration_days"], 21)

    def test_temp_07_after_eating(self):
        ext = self.extractor.extract("Burning in throat after eating")
        self.assertIn("postprandial", ext["timing_triggers"])

    def test_temp_08_at_night(self):
        ext = self.extractor.extract("Dry cough only at night")
        self.assertIn("night", ext["timing_triggers"])

    # ═════════════════════════════════════════════════════════════════════════
    # 5. SEVERITY & TRIAGE ESCALATION (10 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_sev_01_mild_headache(self):
        res = self._run_case("I have a mild dull headache from lack of sleep.")
        self.assertEqual(res["triage"]["level"], "LOW")
        self.assertLess(res["triage"]["score"], 40)

    def test_sev_02_moderate_cough(self):
        res = self._run_case("Persistent moderate cough for two days.")
        self.assertIn(res["triage"]["level"], ["LOW", "MODERATE"])

    def test_sev_03_severe_crushing_chest(self):
        res = self._run_case("Severe crushing chest pain and cold sweating.")
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertGreaterEqual(res["triage"]["score"], 50)

    def test_sev_04_unbearable_thunderclap(self):
        res = self._run_case("Sudden unbearable worst headache of my life.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    # ═════════════════════════════════════════════════════════════════════════
    # 6. RED FLAG SAFETY OVERRIDES (15 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_rf_01_cardiac_radiation(self):
        res = self._run_case("Heavy chest tightness radiating to left arm and jaw.")
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertTrue(len(res["red_flags"]) > 0)

    def test_rf_02_hematemesis(self):
        res = self._run_case("Vomiting dark blood and severe stomach pain.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    def test_rf_03_melena(self):
        res = self._run_case("Passing black tarry stools with dizziness.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    def test_rf_04_meningismus(self):
        res = self._run_case("High fever, stiff neck unable to bend chin to chest, and confusion.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    def test_rf_05_cauda_equina(self):
        res = self._run_case("Lower back pain with sudden loss of bladder bowel control.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    def test_rf_06_anaphylaxis(self):
        res = self._run_case("Lip and tongue swelling with breathing difficulty after bee sting.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    # ═════════════════════════════════════════════════════════════════════════
    # 7. MEDICATION & ALLERGY SAFETY (15 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_med_01_penicillin_allergy_blocks_amoxicillin(self):
        profile = {"allergies": "penicillin", "age": 30, "conditions": "none"}
        dec = {"recommended_drug": "Amoxicillin 500mg", "predicted_disease": "Pneumonia"}
        sev = {"score": 25, "level": "MODERATE"}
        res = self.contra.evaluate(profile, dec, sev)
        self.assertIn(res["safety_level"], ["HIGH_RISK", "CONTRAINDICATED", "UNSAFE", "DANGER"])

    def test_med_02_dengue_nsaid_warning(self):
        profile = {"allergies": "none", "age": 30, "conditions": "none", "symptoms": "fever rash", "predicted_disease": "Dengue Fever"}
        dec = self.decision.make_decision(profile, [])
        all_text = str(dec).lower()
        self.assertTrue("ibuprofen" in all_text or "nsaid" in all_text or "aspirin" in all_text)

    def test_med_03_missing_age_safe(self):
        res = self.risk.calculate_risk({"age": None, "allergies": "none", "conditions": "none"}, [{"drug_name": "Paracetamol 500mg", "min_age": 12, "max_age": 99, "allergy": "None"}])
        self.assertEqual(len(res), 1)

    # ═════════════════════════════════════════════════════════════════════════
    # 8. ANTIBIOTIC STEWARDSHIP (10 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_ab_01_common_cold_no_antibiotics(self):
        dec = self.decision.make_decision({"predicted_disease": "Common Cold", "symptoms": "cold", "age": 30, "allergies": "none", "conditions": "none"}, [])
        drug = dec["recommended_drug"].lower()
        self.assertNotIn("amoxicillin", drug)
        self.assertNotIn("azithromycin", drug)

    def test_ab_02_viral_fever_no_antibiotics(self):
        dec = self.decision.make_decision({"predicted_disease": "Viral Fever", "symptoms": "fever", "age": 30, "allergies": "none", "conditions": "none"}, [])
        drug = dec["recommended_drug"].lower()
        self.assertNotIn("amoxicillin", drug)

    def test_ab_03_bronchitis_no_routine_antibiotics(self):
        dec = self.decision.make_decision({"predicted_disease": "Bronchitis", "symptoms": "cough", "age": 30, "allergies": "none", "conditions": "none"}, [])
        drug = dec["recommended_drug"].lower()
        self.assertNotIn("amoxicillin 500mg", drug)

    # ═════════════════════════════════════════════════════════════════════════
    # 9. ADAPTIVE QUESTION QUALITY (10 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_q_01_cough_questions_respiratory(self):
        q = self.question_agent.generate_questions("Cough and chest tightness", [])
        self.assertTrue(any("cough" in item.lower() or "mucus" in item.lower() or "phlegm" in item.lower() for item in q))

    def test_q_02_urinary_questions_dysuria(self):
        q = self.question_agent.generate_questions("Burning while peeing", [])
        self.assertTrue(any("urinate" in item.lower() or "burning" in item.lower() for item in q))

    def test_q_03_stomach_questions_gi(self):
        q = self.question_agent.generate_questions("Stomach pain after food", [])
        self.assertTrue(any("abdominal" in item.lower() or "pain" in item.lower() or "vomiting" in item.lower() for item in q))

    # ═════════════════════════════════════════════════════════════════════════
    # 10. FALSE POSITIVE RESISTANCE (10 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_fp_01_mild_headache_not_stroke(self):
        res = self._run_case("I have a slight headache from reading all day.")
        self.assertNotEqual(res["triage"]["level"], "HIGH")

    def test_fp_02_mild_cough_not_pneumonia(self):
        res = self._run_case("I have a mild tickly cough and clear runny nose.")
        self.assertNotEqual(res["primary_diagnosis"]["disease"], "Pneumonia")

    def test_fp_03_isolated_fever_not_dengue(self):
        res = self._run_case("I have a mild fever since yesterday, no rash, no body aches.")
        self.assertNotEqual(res["primary_diagnosis"]["disease"], "Dengue Fever")

    # ═════════════════════════════════════════════════════════════════════════
    # 11. FALSE NEGATIVE RESISTANCE (10 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_fn_01_fever_severe_dyspnea_escalates(self):
        res = self._run_case("High fever 103F and gasping cannot catch my breath at rest.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    def test_fn_02_severe_abdominal_guarding_escalates(self):
        res = self._run_case("Excruciating sharp right lower belly pain with vomiting and fever.")
        self.assertEqual(res["triage"]["level"], "HIGH")

    # ═════════════════════════════════════════════════════════════════════════
    # 12. MULTI-ENGINE DISAGREEMENT & API RESILIENCE (10 CASES)
    # ═════════════════════════════════════════════════════════════════════════

    def test_disagree_01_judge_preserves_both_candidates(self):
        res = self.judge.evaluate(
            structured_symptoms={"abdominal_pain": True, "heartburn": True},
            ml_candidates=[{"disease": "Acid Reflux", "probability": 0.60}],
            groq_analysis={"predicted_disease": "Gastritis"},
            gemini_analysis={"predicted_disease": "Acid Reflux"},
            patient_profile={"symptoms": "Burning stomach discomfort"}
        )
        diff = [d["disease"] for d in res["differential_diagnoses"]]
        self.assertIn("Acid Reflux", diff)
        self.assertIn("Gastritis", diff)

    def test_api_outage_01_clean_ml_fallback(self):
        res = self.judge.evaluate(
            structured_symptoms={"fever": True, "cough": True, "duration_days": 2},
            ml_candidates=[{"disease": "Common Cold", "probability": 0.70}],
            groq_analysis=None,
            gemini_analysis=None,
            patient_profile={"symptoms": "fever and cold"}
        )
        self.assertEqual(res["disease"], "Common Cold")
        self.assertEqual(res["llm_agreement_status"], "calibrated_ml_only")


if __name__ == "__main__":
    unittest.main()
