from agents.patient_agent import PatientAgent
from agents.drug_agent import DrugAgent
from agents.risk_agent import RiskAgent
from agents.decision_agent import DecisionAgent
from agents.severity_agent import SeverityAgent
from agents.contraindication_agent import ContraindicationAgent
from agents.diagnosis_supervisor import DiagnosisSupervisor
from agents.interaction_agent import DrugInteractionAgent

# NEW AGENTS
from agents.question_agent import QuestionAgent
from agents.safety_agent import SafetyAgent
from agents.triage_tree_agent import TriageTreeAgent
from agents.diagnostic_safety_gate import DiagnosticSafetyGate, ClinicalOutcomeStatus
from agents.red_flag_engine import RedFlagEngine
from agents.hallucination_validator import HallucinationValidator
from agents.treatment_safety_gate import TreatmentSafetyGate, TreatmentOutcomeStatus


class ClinicalOrchestrator:

    def __init__(self):
        self.patient_agent = PatientAgent()
        self.drug_agent = DrugAgent()
        self.risk_agent = RiskAgent()
        self.decision_agent = DecisionAgent()
        self.severity_agent = SeverityAgent()
        self.contra_agent = ContraindicationAgent()
        self.supervisor = DiagnosisSupervisor()
        self.interaction_agent = DrugInteractionAgent()

        # PHASE 2 & 3 AGENTS
        self.question_agent = QuestionAgent()
        self.safety_agent = SafetyAgent()
        self.triage_tree = TriageTreeAgent()

        # PHASE 4 SAFETY & GUARDRAIL ENGINES
        self.safety_gate = DiagnosticSafetyGate()
        self.red_flag_engine = RedFlagEngine()
        self.hallucination_validator = HallucinationValidator()

        # PHASE 5 TREATMENT & MEDICATION SAFETY GATE
        self.treatment_safety_gate = TreatmentSafetyGate()

    def run_pipeline(self, patient_data):

        reasoning_trace = []

        # -----------------------------
        # 1️⃣ Patient Analysis
        # -----------------------------
        profile = self.patient_agent.analyze_patient(
            age=patient_data.get("age"),
            gender=patient_data.get("gender", "unknown"),
            symptoms=patient_data.get("symptoms", ""),
            allergies=patient_data.get("allergies", "none"),
            conditions=patient_data.get("conditions", "none")
        )

        # -----------------------------
        # 1.1️⃣ Early Return for Multi-Signal INSUFFICIENT_INFORMATION State
        # -----------------------------
        if profile.get("insufficient_information"):
            severity = self.severity_agent.detect_severity(profile)
            rf_eval = self.red_flag_engine.evaluate(
                raw_text=patient_data.get("symptoms", ""),
                structured_symptoms=profile.get("structured_symptoms", {}),
                measurements=patient_data.get("home_measurements", {})
            )
            follow_up_questions = self.question_agent.generate_questions(
                patient_data.get("symptoms", ""),
                []
            )
            
            treatment_info = {
                "predicted_disease": "Insufficient Information",
                "recommended_drug": "None (Assessment Inconclusive)",
                "dosage": "N/A",
                "duration": "N/A",
                "lifestyle": [
                    "Rest and maintain adequate oral fluid hydration",
                    "Monitor for any new or worsening symptoms",
                    "Seek clinical medical evaluation for persistent discomfort"
                ],
                "explanation": "Reported symptoms are insufficient to establish a reliable clinical diagnosis. Further details regarding onset, duration, and specific localized sensations are needed.",
                "when_to_seek_care": "Consult a healthcare professional or visit a local clinic for a physical examination.",
                "warnings": ["⚠️ Insufficient clinical data to safely recommend medication."],
                "treatment_plan": [
                    "1️⃣ Symptom Clarification: Note exact symptom onset and localized changes.",
                    "2️⃣ Supportive Care: Maintain hydration and adequate rest.",
                    "3️⃣ Medical Consultation: Consult a physician if symptoms persist or escalate."
                ]
            }

            return {
                "outcome_status": ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
                "treatment_outcome": TreatmentOutcomeStatus.TREATMENT_BLOCKED.value,
                "treatment_safety": {
                    "gate_passed": False,
                    "allergy_status": "WITHHELD",
                    "contraindication_status": "WITHHELD",
                    "interaction_status": "WITHHELD",
                    "dose_status": "WITHHELD",
                    "stewardship_status": "WITHHELD",
                    "blocking_reasons": ["Chief complaint lacks specific localizing evidence to safely recommend medication."],
                    "warnings": ["Medication withheld: Inconclusive diagnosis."]
                },
                "treatment_options": [],
                "clinician_required": True,
                "primary_diagnosis": {"disease": "Insufficient Information", "flag": "insufficient_information"},
                "differential_diagnoses": [],
                "follow_up_questions": follow_up_questions,
                "treatment": treatment_info,
                "triage": severity,
                "drug_safety": {
                    "safety_level": "CAUTION",
                    "risk_score": 0,
                    "clinical_warnings": ["Medication withheld: Inconclusive diagnosis."],
                    "final_recommendation": "Consult a healthcare provider."
                },
                "drug_interactions": [],
                "supportive_care": treatment_info["lifestyle"],
                "diagnostic_tests": {"required": True, "tests": ["Clinical physical examination"], "urgency": "Routine"},
                "red_flags": rf_eval["triggers"],
                "safety_gate": {
                    "gate_passed": False,
                    "outcome": ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
                    "evidence_threshold_met": False,
                    "red_flags_present": rf_eval["triggers"],
                    "hallucination_detected": False,
                    "unsupported_reasons": ["Chief complaint is non-specific or lacks localizing features."],
                    "contradictions_unresolved": []
                },
                "evidence_summary": {
                    "supporting": [],
                    "contradicting": [],
                    "missing": profile.get("missing_information", ["Specific onset and duration", "Localizing details"]),
                    "uncertainty_level": "uncertain"
                },
                "reasoning_trace": ["Insufficient symptom details to safely isolate a primary diagnosis without guessing."],
                "patient_profile": profile,
                "insufficient_information": True,
                "missing_information": profile.get("missing_information", []),
                "supporting_evidence": profile.get("supporting_evidence", []),
                "contradicting_evidence": profile.get("contradicting_evidence", []),
                "contradictions_detected": profile.get("contradictions_detected", []),
                "confidence_score": 0.0,
                "confidence": {
                    "ml_confidence": profile.get("ml_confidence", 0.0),
                    "diagnostic_confidence": "uncertain",
                    "llm_agreement_status": profile.get("llm_agreement_status", "insufficient_data"),
                    "note": profile.get("confidence_note", "Insufficient symptom data.")
                }
            }

        # profile contains:
        # profile["disease_probabilities"] → Top diseases
        differential = profile.get("disease_probabilities", [])
        if differential:
            reasoning_trace.append(f"Patient profile built. Top symptom match: {differential[0]['disease']} ({round(differential[0]['probability']*100,1)}% confidence).")
        else:
            differential = [{"disease": profile.get("predicted_disease", "Common Cold"), "probability": 0.5}]

        # -----------------------------
        # 2️⃣ Decision Tree Screening
        # -----------------------------
        screened_diseases = self.triage_tree.screen_diseases(
            profile,
            differential
        )
        reasoning_trace.append(f"Triage tree screened {len(screened_diseases)} differential diagnoses for clinical plausibility.")

        # -----------------------------
        # 3️⃣ Supervisor Ranking (Advisory Validator & Safety Annotator)
        # -----------------------------
        established_primary = {
            "disease": profile.get("predicted_disease"),
            "flag": profile.get("flag", "possible"),
            "probability": profile.get("ml_confidence", 0.50)
        }
        diagnosis = self.supervisor.select_primary(
            screened_diseases,
            established_primary=established_primary
        )
        reasoning_trace.append(f"Supervisor confirmed primary diagnosis: {diagnosis['disease']}.")

        # -----------------------------
        # 4️⃣ Safety Filtering
        # -----------------------------
        diagnosis = self.safety_agent.filter_diagnosis(
            profile,
            diagnosis
        )
        if diagnosis.get("flag"):
            reasoning_trace.append(f"Safety agent adjusted diagnosis ({diagnosis['flag']}): {diagnosis['disease']} — over-diagnosis risk reduced.")
        else:
            reasoning_trace.append(f"Safety agent confirmed diagnosis: {diagnosis['disease']} — no over-diagnosis flags raised.")

        # Ensure the profile retains the finalized, filtered diagnosis 
        # so DecisionAgent and RiskAgent don't revert to raw prediction
        profile["predicted_disease"] = diagnosis["disease"]

        # -----------------------------
        # 5️⃣ Follow-up Questions & Missing Information
        # -----------------------------
        follow_up_questions = self.question_agent.generate_questions(
            patient_data.get("symptoms", ""),
            screened_diseases
        )

        # -----------------------------
        # 6️⃣ Drug Recommendation
        # -----------------------------
        drug_options = self.drug_agent.get_drugs_for_differential(
            screened_diseases
        )

        ranked_drugs = self.risk_agent.calculate_risk(
            profile,
            drug_options
        )

        # -----------------------------
        # 7️⃣ Final Treatment Decision
        # -----------------------------
        final_decision = self.decision_agent.make_decision(
            profile,
            ranked_drugs
        )
        reasoning_trace.append(f"Treatment decision: {final_decision['recommended_drug']} prescribed for {final_decision['predicted_disease']}. Dosage: {final_decision.get('dosage', 'N/A')}.")

        # -----------------------------
        # 8️⃣ Severity Detection
        # -----------------------------
        severity = self.severity_agent.detect_severity(
            profile
        )
        reasoning_trace.append(f"Triage severity assessed as {severity['level']} (score: {severity['score']}). {len(severity.get('reasons', []))} risk factor(s) identified.")

        # -----------------------------
        # 9️⃣ Contraindication Check
        # -----------------------------
        safety = self.contra_agent.evaluate(
            profile,
            final_decision,
            severity
        )
        reasoning_trace.append(f"Contraindication check: Safety level = {safety['safety_level']} (risk score: {safety['risk_score']}/100). {len(safety.get('clinical_warnings', []))} warning(s) issued.")

        if "final_recommendation" in safety:
            final_decision["recommended_drug"] = safety["final_recommendation"]

        # -----------------------------
        # 🔟 Drug Interaction Check
        # -----------------------------
        drug_interactions = self.interaction_agent.check_interactions(
            final_decision,
            profile
        )
        if drug_interactions:
            reasoning_trace.append(f"Drug interaction check: {len(drug_interactions)} interaction(s) detected — review warnings before dispensing.")
        else:
            reasoning_trace.append("Drug interaction check: No significant interactions detected with patient's current conditions/medications.")

        # -----------------------------
        # 1️⃣1️⃣ Supportive Care & Lab Recommendations
        # -----------------------------
        from agents.clinical_reference import get_supportive_care_plan, get_recommended_lab_tests
        
        supportive_plan = get_supportive_care_plan(diagnosis["disease"], patient_data.get("symptoms", ""))
        lab_tests = get_recommended_lab_tests(diagnosis["disease"], patient_data.get("symptoms", ""))

        # -----------------------------
        # 1️⃣2️⃣ Phase 4 Diagnostic Safety Gate Arbitration
        # -----------------------------
        cpr = profile.get("cpr")
        safety_gate_result = self.safety_gate.evaluate_gate(
            proposed_diagnosis=diagnosis,
            differential_diagnoses=profile.get("differential_diagnoses", screened_diseases),
            patient_profile=profile,
            cpr=cpr,
            raw_text=patient_data.get("symptoms", ""),
            intake_answers=patient_data.get("intake_answers", {}),
            reasoning_trace=reasoning_trace
        )

        outcome_status = safety_gate_result["outcome_status"]
        red_flag_data = safety_gate_result["red_flag_data"]
        red_flags = red_flag_data.get("triggers", [])

        # Enforce absolute red-flag triage precedence
        if red_flag_data.get("red_flag_detected") or outcome_status == ClinicalOutcomeStatus.RED_FLAG_ESCALATION.value:
            severity["level"] = "HIGH"
            severity["recommendation"] = red_flag_data.get("emergency_message", "🚨 Emergency red flags detected. Seek immediate medical attention.")
            severity["score"] = max(severity.get("score", 0), 85)
            reasoning_trace.append("Diagnostic Safety Gate: Absolute red-flag precedence enforced (Triage escalated to HIGH).")

        # -----------------------------
        # 1️⃣3️⃣ Phase 5 Treatment Safety Gate Arbitration
        # -----------------------------
        treatment_gate_result = self.treatment_safety_gate.evaluate_treatment_gate(
            diagnostic_outcome=outcome_status,
            proposed_treatment=final_decision,
            patient_profile=profile,
            triage=severity,
            red_flags=red_flags,
            differential_diagnoses=screened_diseases
        )
        treatment_outcome = treatment_gate_result["treatment_outcome"]
        final_treatment = treatment_gate_result["adjusted_treatment"]

        reasoning_trace.append(f"Phase 5 Treatment Safety Gate outcome: {treatment_outcome} (Gate passed: {treatment_gate_result['treatment_safety']['gate_passed']}).")

        # -----------------------------
        # 1️⃣4️⃣ Final Structured Response
        # -----------------------------
        return {
            "outcome_status": outcome_status,
            "treatment_outcome": treatment_outcome,
            "primary_diagnosis": diagnosis,
            "differential_diagnoses": screened_diseases[:5],
            "follow_up_questions": follow_up_questions,
            "treatment": final_treatment,
            "treatment_safety": treatment_gate_result["treatment_safety"],
            "treatment_options": treatment_gate_result["treatment_options"],
            "clinician_required": treatment_gate_result["clinician_required"],
            "triage": severity,
            "drug_safety": safety,
            "drug_interactions": drug_interactions,
            "supportive_care": supportive_plan,
            "diagnostic_tests": lab_tests,
            "red_flags": red_flags,
            "safety_gate": safety_gate_result.get("safety_gate", {}),
            "evidence_summary": safety_gate_result.get("evidence_summary", {
                "supporting": profile.get("supporting_evidence", []),
                "contradicting": profile.get("contradicting_evidence", []),
                "missing": profile.get("missing_information", []),
                "uncertainty_level": profile.get("diagnostic_confidence", "moderate")
            }),
            "reasoning_trace": reasoning_trace,
            "patient_profile": profile,
            "insufficient_information": outcome_status == ClinicalOutcomeStatus.INSUFFICIENT_INFORMATION.value,
            "supporting_evidence": profile.get("supporting_evidence", []),
            "contradicting_evidence": profile.get("contradicting_evidence", []),
            "missing_information": profile.get("missing_information", []),
            "contradictions_detected": profile.get("contradictions_detected", []),
            "confidence_score": float(profile.get("ml_confidence", profile.get("disease_probabilities", [{}])[0].get("probability", 1.0))),
            "confidence": {
                "ml_confidence": float(profile.get("ml_confidence", 0.5)),
                "diagnostic_confidence": profile.get("diagnostic_confidence", "moderate"),
                "llm_agreement_status": profile.get("llm_agreement_status", "calibrated"),
                "note": profile.get("confidence_note", "")
            }
        }