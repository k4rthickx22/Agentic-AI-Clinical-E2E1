"""
TestPhase4SafetyGate — Automated Unit Test Suite for Phase 4 Diagnostic Safety Gate.

Validates:
1. DIAGNOSTIC_ASSESSMENT — Well-supported clinical presentation passes gate.
2. RED_FLAG_ESCALATION — Emergency cardiac, neurological, respiratory, and surgical red flags force immediate escalation.
3. INSUFFICIENT_INFORMATION — Non-specific/vague chief complaints safely withhold diagnosis.
4. CONFLICTING_EVIDENCE — Multi-point contradictory findings prevent manufactured certainty.
5. UNSUPPORTED_DIAGNOSIS — Diagnoses lacking cardinal support, contradicting patient denials, or absent from differential are intercepted.
6. NEEDS_MORE_INFORMATION — Incomplete presentations trigger discriminating follow-up requirements.
7. Priority Ordering & Deterministic Arbitration.
"""

import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from agents.diagnostic_safety_gate import DiagnosticSafetyGate, ClinicalOutcomeStatus
from agents.red_flag_engine import RedFlagEngine
from agents.hallucination_validator import HallucinationValidator
from orchestrator.clinical_orchestrator import ClinicalOrchestrator


class TestPhase4SafetyGate(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.gate = DiagnosticSafetyGate()
        cls.red_flag_engine = RedFlagEngine()
        cls.validator = HallucinationValidator()
        cls.orchestrator = ClinicalOrchestrator()

    # ─── 1. DIAGNOSTIC_ASSESSMENT ──────────────────────────────────────────

    def test_state_diagnostic_assessment_supported_presentation(self):
        """Coherent acute presentation with supporting findings passes the safety gate."""
        patient_data = {
            "symptoms": "Runny nose, continuous sneezing, mild sore throat, and low grade fever for 2 days. No breathing difficulty.",
            "age": 25,
            "gender": "male"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertEqual(res["outcome_status"], ClinicalOutcomeStatus.DIAGNOSTIC_ASSESSMENT.value)
        self.assertTrue(res["safety_gate"]["gate_passed"])
        self.assertEqual(res["safety_gate"]["outcome"], "DIAGNOSTIC_ASSESSMENT")
        self.assertIn(res["primary_diagnosis"]["disease"], ["Common Cold", "Acute Upper Respiratory Infection", "Viral Fever"])
        self.assertGreater(len(res["evidence_summary"]["supporting"]), 0)

    # ─── 2. RED_FLAG_ESCALATION ────────────────────────────────────────────

    def test_state_red_flag_cardiac_emergency_override(self):
        """Crushing chest pain radiating to left arm with cold sweats forces RED_FLAG_ESCALATION."""
        patient_data = {
            "symptoms": "Heavy crushing chest pain radiating to left arm and jaw with cold sweating and dizziness.",
            "age": 55,
            "gender": "male"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertEqual(res["outcome_status"], ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value)
        self.assertFalse(res["safety_gate"]["gate_passed"])
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertGreaterEqual(res["triage"]["score"], 80)
        self.assertIn("Emergency", res["treatment"]["recommended_drug"])

    def test_state_red_flag_thunderclap_headache(self):
        """Sudden explosive 'worst headache of life' forces RED_FLAG_ESCALATION."""
        patient_data = {
            "symptoms": "Sudden severe explosive thunderclap headache that struck at maximum intensity in seconds, worst headache of my life.",
            "age": 40,
            "gender": "female"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertEqual(res["outcome_status"], ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value)
        self.assertEqual(res["triage"]["level"], "HIGH")
        self.assertIn("Emergency", res["treatment"]["recommended_drug"])

    def test_state_red_flag_hypoxia_vital_measurement(self):
        """SpO2 reading of 88% triggers immediate respiratory RED_FLAG_ESCALATION."""
        rf_eval = self.red_flag_engine.evaluate(
            raw_text="Shortness of breath and cough",
            measurements={"spo2_percent": 88}
        )
        self.assertTrue(rf_eval["red_flag_detected"])
        self.assertEqual(rf_eval["severity"], "CRITICAL")
        self.assertEqual(rf_eval["action_required"], "EMERGENCY_ESCALATION")

    def test_state_red_flag_hypertensive_crisis_with_symptoms(self):
        """BP 195/125 mmHg with severe headache triggers cardiovascular RED_FLAG_ESCALATION."""
        rf_eval = self.red_flag_engine.evaluate(
            raw_text="Severe throbbing headache and blurred vision",
            measurements={"bp_systolic": 195, "bp_diastolic": 125}
        )
        self.assertTrue(rf_eval["red_flag_detected"])
        self.assertEqual(rf_eval["severity"], "CRITICAL")
        self.assertEqual(rf_eval["action_required"], "EMERGENCY_ESCALATION")

    # ─── 3. INSUFFICIENT_INFORMATION ───────────────────────────────────────

    def test_state_insufficient_information_vague_input(self):
        """Non-specific input like 'feel weak' or 'have pain' returns INSUFFICIENT_INFORMATION without guessing."""
        vague_inputs = ["feel tired", "not feeling well", "have pain", "just weak", "okay", "fine"]
        for v_text in vague_inputs:
            res = self.orchestrator.run_pipeline({"symptoms": v_text, "age": 30})
            self.assertEqual(
                res["outcome_status"],
                ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
                f"Failed for input: {v_text}"
            )
            self.assertFalse(res["safety_gate"]["gate_passed"])
            self.assertEqual(res["primary_diagnosis"]["disease"], "Insufficient Information")
            self.assertTrue("None" in res["treatment"]["recommended_drug"] or "withheld" in str(res["treatment"]).lower())

    # ─── 4. UNSUPPORTED_DIAGNOSIS ──────────────────────────────────────────

    def test_state_unsupported_diagnosis_lacking_cardinal_symptoms(self):
        """Diagnosing Migraine when patient reports burning urination and denies headache is blocked."""
        validation = self.validator.validate(
            proposed_disease="Migraine",
            differential_diagnoses=[{"condition": "UTI", "evidence_score": 0.85}],
            cpr={"positive_symptoms": ["dysuria", "urinary_frequency"], "negative_symptoms": ["headache"]},
            raw_text="Severe burning pain during urination, no headache."
        )
        self.assertFalse(validation["is_grounded"])
        self.assertGreater(len(validation["unsupported_reasons"]), 0)

    def test_state_unsupported_diagnosis_fabricated_lab_assertion(self):
        """Fabricated CT/X-Ray assertions in reasoning trace trigger hallucination detection."""
        validation = self.validator.validate(
            proposed_disease="Pneumonia",
            differential_diagnoses=[{"condition": "Pneumonia", "evidence_score": 0.60}],
            cpr={"positive_symptoms": ["cough"]},
            raw_text="I have a mild dry cough.",
            reasoning_trace=["Patient's chest X-Ray revealed consolidation in the right lower lobe."]
        )
        self.assertTrue(validation["hallucination_detected"])
        self.assertFalse(validation["is_grounded"])

    # ─── 5. CONFLICTING_EVIDENCE ───────────────────────────────────────────

    def test_state_conflicting_evidence_arbitration(self):
        """Top candidate with multiple severe contradictory findings triggers CONFLICTING_EVIDENCE state."""
        gate_res = self.gate.evaluate_gate(
            proposed_diagnosis={"disease": "Common Cold", "evidence_score": 0.20},
            differential_diagnoses=[{
                "condition": "Common Cold",
                "evidence_score": 0.20,
                "contradictory_findings": [
                    {"finding": "dysuria", "status": "contradictory"},
                    {"finding": "jaundice", "status": "contradictory"}
                ],
                "supporting_findings": []
            }],
            patient_profile={"symptoms": "Burning urination and yellow eyes", "insufficient_information": False},
            cpr=None
        )
        self.assertEqual(gate_res["outcome_status"], ClinicalOutcomeStatus.CONFLICTING_EVIDENCE.value)
        self.assertFalse(gate_res["gate_passed"])

    # ─── 6. NEEDS_MORE_INFORMATION ─────────────────────────────────────────

    def test_state_needs_more_information_borderline_evidence(self):
        """Borderline evidence score with multiple missing critical data fields returns NEEDS_MORE_INFORMATION."""
        gate_res = self.gate.evaluate_gate(
            proposed_diagnosis={"disease": "Viral Fever", "evidence_score": 0.35},
            differential_diagnoses=[{
                "condition": "Viral Fever",
                "evidence_score": 0.35,
                "contradictory_findings": [],
                "supporting_findings": [{"finding": "mild warmth"}]
            }],
            patient_profile={
                "symptoms": "Feeling warm since today",
                "insufficient_information": False,
                "missing_information": ["Exact symptom duration in days", "Measured thermometer temperature", "Presence of cough or chills"],
                "intake_completed": False
            },
            cpr=None
        )
        self.assertEqual(gate_res["outcome_status"], ClinicalOutcomeStatus.NEEDS_MORE_INFORMATION.value)
        self.assertFalse(gate_res["gate_passed"])

    # ─── 7. PREVENT OVER-DIAGNOSIS & DOWGRADE RULES ─────────────────────────

    def test_dengue_safety_downgrade_when_cardinal_signs_absent(self):
        """Isolated fever without rash, bleeding, or severe joint pain is safely downgraded from Dengue."""
        patient_data = {
            "symptoms": "Mild fever of 100°F for 1 day. No rash, no bleeding, no joint pain.",
            "age": 30,
            "gender": "male"
        }
        res = self.orchestrator.run_pipeline(patient_data)
        
        self.assertNotEqual(res["primary_diagnosis"]["disease"], "Dengue Fever")
        self.assertIn(res["primary_diagnosis"]["disease"], ["Normal Fever", "Viral Fever", "Common Cold"])


if __name__ == "__main__":
    unittest.main()
