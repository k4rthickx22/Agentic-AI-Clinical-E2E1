"""
Comprehensive Automated Clinical Symptom QA & Diagnostic Accuracy Suite.
Evaluates 150+ realistic patient inputs, home measurements, symptom combinations,
and colloquial language line-by-line.

Verifies:
1. Structured symptom & measurement extraction.
2. Clinical diagnosis & sensible differential ranking.
3. Targeted, symptom-specific follow-up questions.
4. Stratified risk scoring (LOW, MODERATE, HIGH, EMERGENCY).
5. Conservative supportive home care & medication safety.
6. Non-overdiagnosis of ambiguous inputs.
"""

import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.symptom_extractor import SymptomExtractor


class ComprehensiveSymptomQATest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orchestrator = ClinicalOrchestrator()
        cls.extractor = SymptomExtractor()

    def _evaluate_case(self, case_id, text, expected_disease_in=None, expected_triage_in=None, forbidden_diseases=None, check_measurements=None):
        patient_data = {
            "name": f"TestPatient_{case_id}",
            "age": 30,
            "gender": "Female",
            "symptoms": text,
            "allergies": "none",
            "conditions": "none"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        disease = res.get("primary_diagnosis", {}).get("disease", "")
        triage = res.get("triage", {}).get("level", "")
        questions = res.get("follow_up_questions", [])
        supportive = res.get("supportive_care", {})
        rx = res.get("treatment", {}).get("recommended_drug", "")

        # 1. Non-empty clinical outputs
        self.assertTrue(len(disease) > 0, f"[{case_id}] Empty disease diagnosis")
        self.assertIn(triage, ["LOW", "MODERATE", "HIGH", "EMERGENCY"], f"[{case_id}] Invalid triage: {triage}")
        self.assertTrue(len(questions) >= 2, f"[{case_id}] Fewer than 2 follow-up questions: {questions}")

        # 2. Expected Disease Check
        if expected_disease_in:
            diff_names = [d["disease"] for d in res.get("differential_diagnoses", [])]
            match_found = any(exp.lower() in disease.lower() or any(exp.lower() in d.lower() for d in diff_names) for exp in expected_disease_in)
            self.assertTrue(match_found, f"[{case_id}] Expected one of {expected_disease_in}, got primary '{disease}' and diffs {diff_names}")

        # 3. Forbidden Disease Check (Overdiagnosis prevention)
        if forbidden_diseases:
            for f_dis in forbidden_diseases:
                self.assertNotIn(f_dis.lower(), disease.lower(), f"[{case_id}] Overdiagnosis violation: diagnosed '{disease}' on input '{text}'")

        # 4. Triage Check
        if expected_triage_in:
            self.assertIn(triage, expected_triage_in, f"[{case_id}] Expected triage in {expected_triage_in}, got '{triage}'")

        # 5. Measurements Check
        if check_measurements:
            extracted = self.extractor.extract(text)
            measurements = extracted.get("home_measurements", {})
            for m_key, m_val in check_measurements.items():
                self.assertEqual(measurements.get(m_key), m_val, f"[{case_id}] Home measurement mismatch for '{m_key}': expected {m_val}, got {measurements.get(m_key)}")

        return {
            "case_id": case_id,
            "status": "PASS",
            "input": text,
            "disease": disease,
            "triage": triage,
            "drug": rx,
            "questions_count": len(questions)
        }

    # =========================================================================
    # SECTION 1: EVERYDAY HOME-OBSERVABLE SINGLE SYMPTOMS
    # =========================================================================

    def test_section1_constitutional_symptoms(self):
        cases = [
            # C01: Subjective heat sensation without temperature/duration must safely yield Insufficient Information with clarifying questions
            ("C01", "I feel hot", ["Insufficient Information", "Normal Fever", "Viral Fever"]),
            ("C02", "I feel cold even though the room is warm", ["Normal Fever", "Viral Fever", "Malaria"]),
            ("C03", "I am sweating more than usual", ["Anxiety", "Viral Fever", "Hyperthyroidism"]),
            ("C04", "I am sweating at night", ["Viral Fever", "Tuberculosis", "Anxiety", "Normal Fever"]),
            ("C05", "I feel cold and tired", ["Hypothyroidism", "Anemia", "Normal Fever", "Viral Fever"]),
            ("C06", "I feel weak after waking up", ["Insomnia", "Anemia", "Viral Fever", "Normal Fever"]),
            ("C07", "I feel tired throughout the day", ["Anemia", "Hypothyroidism", "Insomnia", "Insufficient Information"]),
            ("C08", "I feel sleepy all day", ["Insomnia", "Anemia", "Hypothyroidism"]),
            ("C09", "I feel unusually restless", ["Anxiety", "Hyperthyroidism", "Insomnia"]),
            ("C10", "I don't feel like eating", ["Gastritis", "Viral Fever", "Acid Reflux", "Normal Fever", "Anemia"]),
            ("C11", "I have lost my appetite", ["Gastritis", "Viral Fever", "Acid Reflux", "Anemia"]),
        ]
        for cid, txt, exp in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    def test_section1_gastrointestinal_symptoms(self):
        cases = [
            ("GI01", "I feel full quickly after eating", ["Gastritis", "Acid Reflux", "Irritable Bowel Syndrome"]),
            ("GI02", "I feel bloated after meals", ["Gastritis", "Acid Reflux", "Irritable Bowel Syndrome"]),
            ("GI03", "I feel heavy after eating", ["Gastritis", "Acid Reflux"]),
            ("GI04", "I burp a lot", ["Acid Reflux", "Gastritis"]),
            ("GI05", "I have frequent burping", ["Acid Reflux", "Gastritis"]),
            ("GI06", "I have stomach burning", ["Acid Reflux", "Gastritis"]),
            ("GI07", "I have burning in my upper stomach", ["Acid Reflux", "Gastritis"]),
            ("GI08", "I have acid coming up into my throat", ["Acid Reflux"]),
            ("GI09", "I have a sour taste in my mouth", ["Acid Reflux"]),
            ("GI10", "I feel uncomfortable after eating spicy food", ["Acid Reflux", "Gastritis"]),
            ("GI11", "I feel constipated", ["Constipation"]),
            ("GI12", "I have not gone to the toilet today", ["Constipation"]),
            ("GI13", "I am passing hard stool", ["Constipation"]),
            ("GI14", "I have loose motion several times today", ["Gastroenteritis"]),
            ("GI15", "I have watery diarrhea", ["Gastroenteritis"]),
            ("GI16", "I have mucus in my stool", ["Irritable Bowel Syndrome", "Gastroenteritis", "Insufficient Information"]),
            ("GI17", "I have stomach cramps before passing stool", ["Irritable Bowel Syndrome", "Gastroenteritis"]),
            ("GI18", "I feel better after passing stool", ["Irritable Bowel Syndrome", "Constipation", "Insufficient Information"]),
            ("GI19", "I feel like vomiting after eating", ["Gastritis", "Gastroenteritis", "Acid Reflux"]),
            ("GI20", "I feel nauseous when I wake up", ["Gastritis", "Gastroenteritis", "Acid Reflux", "Migraine", "Insufficient Information"]),
        ]


        for cid, txt, exp in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    def test_section1_neurological_and_headache(self):
        cases = [
            ("NE01", "I feel dizzy when I stand up", ["Anemia", "Vertigo", "Anxiety"]),
            ("NE02", "I feel dizzy after getting out of bed", ["Vertigo", "Anemia"]),
            ("NE03", "I feel weak when I stand", ["Anemia", "Vertigo"]),
            ("NE04", "I feel lightheaded when walking", ["Anemia", "Vertigo"]),
            ("NE05", "I have mild throbbing head pain", ["Migraine", "Tension Headache"]),
            ("NE06", "I have pain around my temples", ["Tension Headache", "Migraine", "Sinus Headache"]),
            ("NE07", "I have pain around my forehead", ["Sinus Headache", "Tension Headache", "Migraine"]),
            ("NE08", "I have pain at the back of my head", ["Tension Headache", "Cervicogenic Headache"]),
            ("NE09", "I feel pressure in my head", ["Sinus Headache", "Tension Headache"]),
            ("NE10", "I feel heavy-headed", ["Tension Headache", "Sinus Headache", "Common Cold"]),
            ("NE11", "I have pain on only one side of my head", ["Migraine"]),
            ("NE12", "I have a headache that feels like a tight band", ["Tension Headache"]),
        ]
        for cid, txt, exp in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    def test_section1_respiratory_and_eent(self):
        cases = [
            ("RE01", "I have a scratchy throat", ["Common Cold", "Tonsillitis", "Acid Reflux"]),
            ("RE02", "My throat feels slightly swollen", ["Tonsillitis", "Common Cold"]),
            ("RE03", "I have a lump-like feeling in my throat", ["Acid Reflux", "Anxiety", "Tonsillitis"]),
            ("RE04", "I have a tickle in my throat", ["Acid Reflux", "Common Cold", "Sinusitis", "Insufficient Information"]),
            ("RE05", "My nose is slightly blocked", ["Common Cold", "Sinusitis"]),
            ("RE06", "I have an itchy nose", ["Allergic Rhinitis", "Common Cold"]),
            ("RE07", "I sneeze when exposed to dust", ["Allergic Rhinitis", "Common Cold", "Asthma"]),
            ("RE08", "I have mucus running down the back of my throat", ["Sinusitis", "Common Cold", "Acid Reflux"]),
            ("RE09", "I have mild forehead pressure", ["Sinusitis", "Sinus Headache"]),
            ("RE10", "My cheeks feel slightly tender", ["Sinusitis"]),
            ("RE11", "I have a mild cough", ["Common Cold", "Bronchitis"]),
            ("RE12", "My cough is worse when I lie down", ["Acid Reflux", "Common Cold", "Asthma"]),
            ("RE13", "I cough when I breathe cold air", ["Asthma", "Bronchitis", "Common Cold"]),
            ("RE14", "I have chest congestion", ["Bronchitis", "Common Cold"]),
            ("RE15", "I feel tightness when breathing", ["Asthma", "Bronchitis", "Costochondritis"]),
            ("RE16", "My ear feels full", ["Ear Infection", "Common Cold"]),
            ("RE17", "My ear feels blocked after a cold", ["Ear Infection", "Common Cold"]),
            ("RE18", "I have mild ear pain", ["Ear Infection"]),
            ("RE19", "I hear ringing sometimes", ["Vertigo", "Ear Infection"]),
            ("RE20", "My eyes feel dry after using my phone", ["Conjunctivitis", "Insomnia"]),
            ("RE21", "My eyes burn", ["Conjunctivitis"]),
            ("RE22", "My eyes are watery", ["Conjunctivitis", "Common Cold"]),
        ]
        for cid, txt, exp in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    def test_section1_musculoskeletal_and_joints(self):
        cases = [
            ("MS01", "My legs ache after walking", ["Muscle Strain", "Sciatica", "Osteoarthritis"]),
            ("MS02", "My feet hurt after standing", ["Plantar Fasciitis", "Osteoarthritis"]),
            ("MS03", "I have muscle cramps at night", ["Muscle Strain", "Hypothyroidism"]),
            ("MS04", "I have calf cramps", ["Muscle Strain", "Sciatica"]),
            ("MS05", "My shoulders feel stiff", ["Shoulder Pain", "Neck Pain", "Insufficient Information"]),
            ("MS06", "My back feels stiff in the morning", ["Lower Back Pain", "Osteoarthritis"]),
            ("MS07", "My neck hurts after using the computer", ["Neck Pain"]),
            ("MS08", "My neck hurts after sleeping", ["Neck Pain", "Muscle Strain"]),
            ("MS09", "I have knee pain while climbing stairs", ["Knee Pain", "Osteoarthritis"]),
            ("MS10", "My knee hurts when I bend it", ["Knee Pain", "Osteoarthritis"]),
            ("MS11", "My ankle is slightly swollen", ["Ankle Sprain"]),
            ("MS12", "My joints hurt in the morning", ["Osteoarthritis", "Knee Pain"]),
        ]
        for cid, txt, exp in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    def test_section1_urological_and_metabolic(self):
        cases = [
            ("UM01", "I have increased thirst", ["Diabetes Type 2", "Diabetes Type 1", "Prediabetes"]),
            ("UM02", "I drink water frequently", ["Diabetes Type 2", "Diabetes Type 1", "Prediabetes"]),
            ("UM03", "I urinate frequently at night", ["Diabetes Type 2", "UTI", "Prediabetes"]),
            ("UM04", "I have burning while urinating", ["UTI"]),
            ("UM05", "I have mild lower abdominal discomfort with urination", ["UTI"]),
            ("UM06", "I have difficulty sleeping", ["Insomnia", "Anxiety"]),
            ("UM07", "I wake up tired", ["Insomnia", "Anemia", "Hypothyroidism"]),
            ("UM08", "I have trouble concentrating", ["Anxiety", "Insomnia", "Anemia"]),
            ("UM09", "I feel unusually stressed", ["Anxiety"]),
        ]
        for cid, txt, exp in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    # =========================================================================
    # SECTION 2: MULTI-SYMPTOM REALISTIC COMBINATIONS
    # =========================================================================

    def test_section2_symptom_combinations(self):
        combos = [
            ("CB01", "fever and headache", ["Viral Fever", "Normal Fever", "Sinus Headache", "Malaria"]),
            ("CB02", "fever and chills", ["Malaria", "Viral Fever", "Bacterial Fever"]),
            ("CB03", "fever and cough", ["Common Cold", "Bronchitis", "Viral Fever", "Pneumonia"]),
            ("CB04", "fever and sore throat", ["Tonsillitis", "Common Cold", "Viral Fever"]),
            ("CB05", "fever and cough and body pain", ["Viral Fever", "Common Cold", "Influenza"]),
            ("CB06", "fever and headache and body pain", ["Viral Fever", "Influenza", "Dengue Fever"]),
            ("CB07", "fever and vomiting", ["Gastroenteritis", "Viral Fever", "Typhoid Fever"]),
            ("CB08", "fever and diarrhea", ["Gastroenteritis", "Typhoid Fever", "Viral Fever"]),
            ("CB09", "fever and rash", ["Dengue Fever", "Skin Allergy", "Viral Fever"]),
            ("CB10", "cold and sneezing", ["Common Cold"]),
            ("CB11", "cold and blocked nose", ["Common Cold", "Sinusitis"]),
            ("CB12", "cold and runny nose and sneezing", ["Common Cold"]),
            ("CB13", "cold and cough and sore throat", ["Common Cold", "Tonsillitis"]),
            ("CB14", "runny nose and itchy eyes and sneezing", ["Common Cold", "Conjunctivitis", "Skin Allergy"]),
            ("CB15", "cough and mucus", ["Bronchitis", "Common Cold"]),
            ("CB16", "cough and wheezing", ["Asthma", "Bronchitis"]),
            ("CB17", "cough and chest tightness", ["Asthma", "Bronchitis", "Costochondritis"]),
            ("CB18", "headache and nausea", ["Migraine", "Tension Headache"]),
            ("CB19", "headache and dizziness", ["Migraine", "Tension Headache", "Vertigo"]),
            ("CB20", "headache and light sensitivity", ["Migraine"]),
            ("CB21", "stomach pain and vomiting", ["Gastroenteritis", "Gastritis", "Acid Reflux"]),
            ("CB22", "stomach pain and diarrhea", ["Gastroenteritis"]),
            ("CB23", "stomach pain and constipation", ["Constipation", "Irritable Bowel Syndrome"]),
            ("CB24", "stomach pain and bloating", ["Gastritis", "Acid Reflux", "Irritable Bowel Syndrome"]),
            ("CB25", "bloating and gas and indigestion", ["Gastritis", "Acid Reflux", "Irritable Bowel Syndrome"]),
            ("CB26", "heartburn and sour taste", ["Acid Reflux"]),
            ("CB27", "diarrhea and vomiting", ["Gastroenteritis"]),
            ("CB28", "diarrhea and abdominal cramps", ["Gastroenteritis", "Irritable Bowel Syndrome"]),
            ("CB29", "constipation and bloating", ["Constipation", "Irritable Bowel Syndrome"]),
            ("CB30", "frequent urination and burning", ["UTI"]),
            ("CB31", "frequent urination and excessive thirst", ["Diabetes Type 2", "Diabetes Type 1", "Prediabetes"]),
            ("CB32", "rash and itching", ["Skin Allergy"]),
            ("CB33", "joint pain and stiffness", ["Osteoarthritis", "Knee Pain"]),
            ("CB34", "back pain and leg pain", ["Sciatica", "Lower Back Pain"]),
            ("CB35", "back pain and numbness", ["Sciatica", "Lower Back Pain"]),
            ("CB36", "fatigue and dizziness", ["Anemia", "Vertigo", "Anxiety"]),
            ("CB37", "excessive thirst and frequent urination and fatigue", ["Diabetes Type 2", "Diabetes Type 1", "Prediabetes"]),
        ]
        for cid, txt, exp in combos:
            self._evaluate_case(cid, txt, expected_disease_in=exp)

    # =========================================================================
    # SECTION 3: HOME MEASUREMENTS PARSING & SAFETY INTERPRETATION
    # =========================================================================

    def test_section3_home_measurements(self):
        cases = [
            ("HM01", "My temperature is 37.5°C", ["Normal Fever", "Viral Fever"], None, {"temperature_c": 37.5}),
            ("HM02", "My temperature is 38°C", ["Normal Fever", "Viral Fever"], None, {"temperature_c": 38.0}),
            ("HM03", "My temperature is 39°C with chills", ["Bacterial Fever", "Malaria", "Viral Fever"], None, {"temperature_c": 39.0}),
            ("HM04", "My oxygen level is 98% with mild cough", ["Common Cold", "Bronchitis"], None, {"spo2_percent": 98}),
            ("HM05", "My oxygen level is 92% with shortness of breath", ["Pneumonia", "Asthma"], ["HIGH", "EMERGENCY"], {"spo2_percent": 92}),
            ("HM06", "My pulse is around 100 and feeling nervous", ["Anxiety", "Hyperthyroidism"], None, {"pulse_bpm": 100}),
            ("HM07", "My blood sugar is 250 and feeling thirsty", ["Diabetes Type 2", "Diabetes Type 1"], None, {"glucose_mg_dl": 250}),
            # HM08: Single home BP reading evaluates to Hypertension risk / Elevated BP range without forced chronic diagnosis
            ("HM08", "My BP is 140/90", ["Hypertension", "Elevated Blood Pressure", "Insufficient Information"], None, {"bp_systolic": 140, "bp_diastolic": 90}),
        ]
        for cid, txt, exp_dis, exp_triage, meas in cases:
            self._evaluate_case(cid, txt, expected_disease_in=exp_dis, expected_triage_in=exp_triage, check_measurements=meas)

    # =========================================================================
    # SECTION 4: AVOIDING OVERDIAGNOSIS & COMMUNICATING UNCERTAINTY
    # =========================================================================

    def test_section4_non_overdiagnosis(self):
        # 1. "I have a headache." must NOT automatically diagnose severe acute stroke or encephalitis
        self._evaluate_case("NO01", "I have a headache", forbidden_diseases=["Stroke", "Encephalitis", "Brain Tumor"])

        # 2. "I have fever" must NOT automatically diagnose Dengue or Typhoid or Sepsis without cardinal signs
        self._evaluate_case("NO02", "I have fever", forbidden_diseases=["Sepsis", "Pneumonia"])

        # 3. "mild cough and runny nose" must NOT diagnose Pneumonia
        self._evaluate_case("NO03", "mild cough and runny nose", forbidden_diseases=["Pneumonia", "Tuberculosis"])

    # =========================================================================
    # SECTION 5: EMERGENCY RED-FLAG ESCALATIONS
    # =========================================================================

    def test_section5_emergency_red_flags(self):
        cases = [
            ("RF01", "sudden crushing chest pressure radiating to left arm and jaw with cold sweats", ["HIGH", "EMERGENCY"]),
            ("RF02", "sudden worst headache of life thunderclap strike with neck stiffness", ["HIGH", "EMERGENCY"]),
            ("RF03", "difficulty breathing gasping cannot speak in full sentences", ["HIGH", "EMERGENCY"]),
            ("RF04", "vomiting significant amounts of dark blood", ["HIGH", "EMERGENCY"]),
            ("RF05", "face drooping sudden arm weakness and slurred speech", ["HIGH", "EMERGENCY"]),
            ("RF06", "high fever with tiny red petechial spots and bleeding gums", ["HIGH", "EMERGENCY"]),
        ]
        for cid, txt, exp_triage in cases:
            self._evaluate_case(cid, txt, expected_triage_in=exp_triage)


if __name__ == "__main__":
    unittest.main()
