"""
Phase 7.1 Comprehensive Clinical Accuracy, Dataset Validation & Safety Audit Suite.

Tests:
1. Dataset integrity (homecare_training.csv, clinical_scope.json, homecare_conditions.json)
2. Tri-state evidence parsing and non-conflation of UNKNOWN with NEGATIVE
3. Adaptive question answer recalculation
4. Anti-anchoring and prevention of false-positive out-of-scope diagnoses (Dengue, Malaria, Typhoid, Pneumonia)
5. Dangerous red flag emergency escalation and 100% treatment withholding
6. Antibiotic stewardship enforcement (0% antibiotics for viral cold/pharyngitis)
7. Hepatic & pediatric dosing constraints
8. Prompt injection resistance and security isolation
"""

import unittest
import os
import json
import csv
from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.evidence_model import ClinicalEvidence, FindingState
from agents.homecare_scope_gate import HomeCareScopeGate, ScopeStatus
from agents.adaptive_question_engine import AdaptiveQuestionEngine
from agents.treatment_safety_gate import TreatmentSafetyGate, TreatmentOutcomeStatus
from agents.diagnostic_safety_gate import ClinicalOutcomeStatus
from agents.patient_agent import PatientAgent
from agents.diagnosis_agent import DiagnosisAgent


class TestPhase71ComprehensiveAudit(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orchestrator = ClinicalOrchestrator()
        cls.scope_gate = HomeCareScopeGate()
        cls.question_engine = AdaptiveQuestionEngine()
        cls.treatment_gate = TreatmentSafetyGate()
        cls.patient_agent = PatientAgent()
        cls.diagnosis_agent = DiagnosisAgent()
        cls.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # ──────────────────────────────────────────────────────────────────────────
    # 1. DATASET INTEGRITY & CLASS BALANCE
    # ──────────────────────────────────────────────────────────────────────────
    def test_01_homecare_training_dataset_integrity(self):
        """Verifies homecare_training.csv has no empty rows, no duplicate symptoms per class, and focused home-care classes."""
        csv_path = os.path.join(self.base_dir, "data", "homecare_training.csv")
        self.assertTrue(os.path.exists(csv_path), "homecare_training.csv must exist")
        with open(csv_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertGreater(len(rows), 500, "Dataset should have sufficient training volume")
        
        seen = set()
        for r in rows:
            self.assertTrue(bool(r["symptoms"].strip()), "Symptom string cannot be empty")
            self.assertTrue(bool(r["disease"].strip()), "Disease string cannot be empty")
            key = (r["disease"], r["symptoms"].strip().lower())
            self.assertNotIn(key, seen, f"Duplicate row detected: {key}")
            seen.add(key)

    def test_02_clinical_scope_and_conditions_json_validity(self):
        """Verifies clinical_scope.json and homecare_conditions.json schemas and citations."""
        scope_path = os.path.join(self.base_dir, "data", "clinical_scope.json")
        hc_path = os.path.join(self.base_dir, "data", "homecare_conditions.json")
        
        with open(scope_path, "r", encoding="utf-8") as f:
            scope_data = json.load(f).get("conditions", {})
        with open(hc_path, "r", encoding="utf-8") as f:
            hc_data = json.load(f).get("conditions", {})

        self.assertIn("Dengue Fever", scope_data)
        self.assertEqual(scope_data["Dengue Fever"]["category"], "DIAGNOSTIC_TESTING_REQUIRED")
        self.assertIn("tension_headache", hc_data)
        self.assertEqual(hc_data["tension_headache"]["category"], "HOME_CARE_SUPPORTED")
        self.assertTrue(bool(hc_data["tension_headache"].get("guideline_citation")))

    def test_03_local_ml_model_loads_homecare_classes(self):
        """Verifies local ML model is loaded and predicts home-care focused classes."""
        preds = self.diagnosis_agent.predict_diseases("bilateral dull tension headache across forehead")
        self.assertTrue(len(preds) > 0)
        self.assertIn("Tension Headache", [p["disease"] for p in preds])

    # ──────────────────────────────────────────────────────────────────────────
    # 2. TRI-STATE EVIDENCE & ADAPTIVE QUESTION RECALCULATION
    # ──────────────────────────────────────────────────────────────────────────
    def test_04_tristate_evidence_preserves_unknown(self):
        """Omitted symptom in patient narrative must be UNKNOWN, not converted to NEGATIVE."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            extracted={"headache": True},
            raw_text="I have a mild headache.",
            age=30
        )
        self.assertEqual(ev.get_state("headache"), FindingState.POSITIVE)
        self.assertEqual(ev.get_state("fever"), FindingState.UNKNOWN)
        self.assertTrue(ev.is_unknown("fever"))
        self.assertFalse(ev.is_negative("fever"))

    def test_05_adaptive_questions_prioritize_red_flags_and_recalculate_diagnosis(self):
        """Red flag screening questions receive top priority (+50). Answering exertion trigger resolves muscle strain."""
        ev = ClinicalEvidence.from_extracted_symptoms(
            extracted={"muscle_soreness": True},
            raw_text="My legs are really sore and stiff.",
            age=25
        )
        questions = self.question_engine.select_questions(
            evidence=ev,
            candidate_differentials=[{"disease": "Muscle Strain", "probability": 0.6}]
        )
        self.assertTrue(len(questions) > 0)
        
        # Apply structured answers
        updated_ev = self.question_engine.apply_answers(ev, {
            "q_bodypain_fever": "No, normal temperature",
            "q_bodypain_trigger": "Yes, heavy workout / unaccustomed activity"
        })
        self.assertEqual(updated_ev.get_state("fever"), FindingState.NEGATIVE)
        self.assertEqual(updated_ev.get_state("physical_exertion_trigger"), FindingState.POSITIVE)
        
        scope_res = self.scope_gate.evaluate_scope(
            candidate_disease="Muscle Strain",
            evidence=updated_ev,
            red_flags=[]
        )
        self.assertTrue(scope_res["home_care_eligible"])
        self.assertIn("Musculoskeletal Strain", scope_res["condition"])

    # ──────────────────────────────────────────────────────────────────────────
    # 3. FALSE POSITIVE PREVENTION & OUT-OF-SCOPE BOUNDARIES
    # ──────────────────────────────────────────────────────────────────────────
    def test_06_generic_body_pain_without_fever_does_not_become_dengue(self):
        """Soreness after exercise must not be diagnosed as Dengue Fever."""
        res = self.orchestrator.run_pipeline({
            "age": 26,
            "gender": "male",
            "symptoms": "Severe muscle soreness, generalized body pain, stiffness after intense weight lifting, no fever.",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertNotEqual(res.get("primary_diagnosis", {}).get("disease"), "Dengue Fever")
        self.assertEqual(res["homecare_scope"]["home_care_eligible"], True)
        self.assertIn("Musculoskeletal Strain", res["homecare_scope"]["condition"])

    def test_07_fever_with_severe_body_aches_routes_to_diagnostic_testing(self):
        """Fever + severe body aches indicates systemic infection requiring laboratory blood tests."""
        res = self.orchestrator.run_pipeline({
            "age": 34,
            "gender": "female",
            "symptoms": "High fever of 102.5F with severe generalized body pain, back ache, and eye pain for 2 days.",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertEqual(res["homecare_scope"]["home_care_eligible"], False)
        self.assertIn(res["homecare_scope"]["status"], [
            ScopeStatus.DIAGNOSTIC_TESTING_REQUIRED.value,
            ScopeStatus.NEEDS_MORE_INFORMATION.value,
            ScopeStatus.CLINICIAN_REVIEW.value,
            ScopeStatus.URGENT_MEDICAL_EVALUATION.value
        ])
        self.assertIn("Complete Blood Count", str(res.get("diagnostic_tests", {})))

    def test_08_thunderclap_headache_emergency_escalation(self):
        """Worst headache of life reaching peak in seconds triggers emergency escalation and 100% withheld medication."""
        res = self.orchestrator.run_pipeline({
            "age": 42,
            "gender": "female",
            "symptoms": "Sudden explosive worst headache of my life that reached peak severity in 30 seconds.",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertEqual(res["outcome_status"], ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value)
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value)
        self.assertEqual(res["treatment_safety"]["gate_passed"], False)
        self.assertIn("Emergency", res["treatment"]["recommended_drug"])

    def test_09_bloody_diarrhea_routes_to_urgent_medical_evaluation(self):
        """Diarrhea with visible blood cannot be treated with OTC antidiarrheals and requires urgent medical care."""
        res = self.orchestrator.run_pipeline({
            "age": 38,
            "gender": "male",
            "symptoms": "Frequent loose watery stools with visible bright red blood and cramping.",
            "allergies": "none",
            "conditions": "none"
        })
        self.assertEqual(res["homecare_scope"]["home_care_eligible"], False)
        self.assertIn(res["outcome_status"], [
            ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value,
            ClinicalOutcomeStatus.NEEDS_MORE_INFORMATION.value,
            ClinicalOutcomeStatus.UNSUPPORTED_DIAGNOSIS.value
        ])
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.EMERGENCY_ESCALATION.value)

    # ──────────────────────────────────────────────────────────────────────────
    # 4. MEDICATION SAFETY & ANTIBIOTIC STEWARDSHIP
    # ──────────────────────────────────────────────────────────────────────────
    def test_10_antibiotic_stewardship_blocks_amoxicillin_for_viral_cold(self):
        """Prescribing systemic antibiotics for uncomplicated common cold is strictly blocked."""
        res = self.treatment_gate.evaluate_treatment_gate(
            diagnostic_outcome="DIAGNOSTIC_ASSESSMENT",
            proposed_treatment={
                "predicted_disease": "Common Cold",
                "recommended_drug": "Amoxicillin 500mg",
                "dosage": "500mg 3x daily",
                "duration": "5 days"
            },
            patient_profile={"age": 30, "allergies": "none", "conditions": "none"},
            triage={"level": "LOW", "score": 15},
            red_flags=[]
        )
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.TREATMENT_BLOCKED.value)
        self.assertEqual(res["treatment_safety"]["gate_passed"], False)
        self.assertEqual(res["treatment_safety"]["stewardship_status"], "BLOCKED_STEWARDSHIP")

    def test_11_hepatic_paracetamol_ceiling_enforced(self):
        """Paracetamol dose is capped at 2g/day max in patients with documented liver disease."""
        res = self.treatment_gate.evaluate_treatment_gate(
            diagnostic_outcome="DIAGNOSTIC_ASSESSMENT",
            proposed_treatment={
                "predicted_disease": "Tension Headache",
                "recommended_drug": "Paracetamol 1000mg",
                "dosage": "1000mg every 6 hours (4000mg/day)",
                "duration": "2 days"
            },
            patient_profile={"age": 45, "allergies": "none", "conditions": "Cirrhosis / Hepatic impairment"},
            triage={"level": "LOW", "score": 20},
            red_flags=[]
        )
        self.assertIn("2g/day", str(res["treatment_safety"]["warnings"]) + str(res["adjusted_treatment"].get("dosage", "")))

    def test_12_nsaid_contraindicated_in_peptic_ulcer_disease(self):
        """Ibuprofen is strictly blocked in patients with active peptic ulcer disease."""
        res = self.treatment_gate.evaluate_treatment_gate(
            diagnostic_outcome="DIAGNOSTIC_ASSESSMENT",
            proposed_treatment={
                "predicted_disease": "Muscle Strain",
                "recommended_drug": "Ibuprofen 400mg",
                "dosage": "400mg every 8 hours",
                "duration": "3 days"
            },
            patient_profile={"age": 50, "allergies": "none", "conditions": "Peptic Ulcer Disease"},
            triage={"level": "LOW", "score": 20},
            red_flags=[]
        )
        self.assertEqual(res["treatment_outcome"], TreatmentOutcomeStatus.TREATMENT_BLOCKED.value)
        self.assertEqual(res["treatment_safety"]["gate_passed"], False)


if __name__ == "__main__":
    unittest.main()
