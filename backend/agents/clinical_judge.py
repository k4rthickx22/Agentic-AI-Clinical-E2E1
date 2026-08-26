"""
ClinicalJudge — Multi-Engine Synthesis & Diagnostic Decision-Support Layer.

Responsibilities:
1. Coordinates ClinicalProblemRepresentation and DifferentialEngine.
2. Receives independent signals from ML classifier, Groq reasoning, and Gemini reasoning.
3. Synthesizes consensus, reconciles contradictions, and handles disagreements without blindly choosing one LLM or ML prior.
4. Distinguishes certainty tiers: 'likely', 'suspected', 'possible', 'insufficient_information',
   'urgent_evaluation_required', and 'confirmed_pattern'.
5. Produces rich, provenance-tracked structured differential objects.
"""

from typing import Dict, Any, List, Optional
from agents.differential_engine import DifferentialEngine, ClinicalProblemRepresentation


class ClinicalJudge:
    """Clinical Decision-Support & Synthesis Judge."""

    HIGH_RISK_INFECTIONS = {
        "Dengue Fever", "Malaria", "Typhoid Fever", "Pneumonia", "Sepsis", "Meningitis"
    }

    CONFIRMATORY_LAB_KEYWORDS = (
        "tested positive", "lab report confirms", "blood test showed", "x-ray showed",
        "ct scan showed", "ultrasound confirmed", "diagnosed with", "biopsy",
        "hba1c of", "confirmed by doctor", "swab positive"
    )

    def __init__(self):
        self.engine = DifferentialEngine()

    def evaluate(
        self,
        structured_symptoms: Dict[str, Any],
        ml_candidates: List[Dict[str, Any]],
        groq_analysis: Optional[Dict[str, Any]] = None,
        gemini_analysis: Optional[Dict[str, Any]] = None,
        patient_profile: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        patient_profile = patient_profile or {}
        raw_symptoms_text = str(patient_profile.get("symptoms", "")).lower()

        # 1. Detect explicit laboratory / clinical confirmation in patient text
        has_lab_confirmation = any(kw in raw_symptoms_text for kw in self.CONFIRMATORY_LAB_KEYWORDS)

        # 2. Build Structured Clinical Problem Representation
        cpr = self.engine.build_problem_representation(
            structured_symptoms=structured_symptoms,
            raw_text=raw_symptoms_text,
            patient_profile=patient_profile
        )

        # 3. Multi-Signal Insufficient Information Evaluation
        if cpr.is_insufficient:
            missing_info = [
                "Primary chief complaint or specific location of discomfort",
                "Duration and onset of symptoms (e.g. how many days)",
                "Severity and progression of symptoms",
                "Associated signs (measured temperature, cough, pain character, gastrointestinal symptoms)"
            ]
            return {
                "disease": "Insufficient Information",
                "condition": "Insufficient Information",
                "flag": "insufficient_information",
                "diagnostic_confidence": "uncertain",
                "ml_confidence": float(ml_candidates[0].get("probability", 0.0)) if ml_candidates else 0.0,
                "evidence_score": 0.0,
                "llm_agreement_status": "insufficient_data",
                "insufficient_information": True,
                "confidence_note": "Symptom details are insufficient to determine a clinically plausible diagnosis without guessing.",
                "supporting_evidence": [],
                "contradicting_evidence": [],
                "missing_information": missing_info,
                "contradictions_detected": cpr.contradictions_detected,
                "differential_diagnoses": [],
                "flag_note": "Please provide more specific details regarding symptom onset, duration, and localized sensations."
            }

        # 4. Multi-Source Candidate Generation
        candidate_tuples = self.engine.generate_candidates(
            cpr=cpr,
            ml_candidates=ml_candidates,
            groq_analysis=groq_analysis,
            gemini_analysis=gemini_analysis
        )

        # 5. Evaluate and Rank Differential
        ranked_diffs = self.engine.rank_differential(cpr, candidate_tuples)

        # 6. Extract LLM predictions for concordance analysis
        groq_disease = groq_analysis.get("predicted_disease") if groq_analysis else None
        gemini_disease = gemini_analysis.get("predicted_disease") if gemini_analysis else None
        top_ml_disease = ml_candidates[0].get("disease", "Unknown") if ml_candidates else "Unknown"
        top_ml_prob = float(ml_candidates[0].get("probability", 0.0)) if ml_candidates else 0.0

        llm_agreement = False
        if groq_disease and gemini_disease:
            llm_agreement = (
                groq_disease.lower().strip() == gemini_disease.lower().strip()
                or groq_disease.lower() in gemini_disease.lower()
                or gemini_disease.lower() in groq_disease.lower()
            )

        # 6. Evaluate Multi-Engine Concordance & Primary Selection
        if groq_disease and gemini_disease and llm_agreement:
            primary_name = groq_disease
            agreement_status = "unanimous_llm_consensus"
        elif groq_disease and not gemini_disease:
            primary_name = groq_disease
            agreement_status = "groq_independent"
        elif gemini_disease and not groq_disease:
            primary_name = gemini_disease
            agreement_status = "gemini_independent"
        elif groq_disease and gemini_disease and not llm_agreement:
            groq_match_ml = groq_disease.lower() in top_ml_disease.lower() or top_ml_disease.lower() in groq_disease.lower()
            gemini_match_ml = gemini_disease.lower() in top_ml_disease.lower() or top_ml_disease.lower() in gemini_disease.lower()
            if groq_match_ml and not gemini_match_ml:
                primary_name = groq_disease
                agreement_status = "groq_ml_alignment"
            elif gemini_match_ml and not groq_match_ml:
                primary_name = gemini_disease
                agreement_status = "gemini_ml_alignment"
            else:
                primary_name = groq_disease
                agreement_status = "llm_divergence_noted"
        else:
            primary_name = top_ml_disease if top_ml_disease != "Unknown" else (ranked_diffs[0]["condition"] if ranked_diffs else "Unknown")
            agreement_status = "calibrated_ml_only"

        # Check if candidate has severe contradiction in evidence or lacks cardinal signs while alternative is strongly supported
        top_ranked_name = ranked_diffs[0]["condition"] if ranked_diffs else primary_name
        primary_eval = next((d for d in ranked_diffs if d["condition"].lower() == primary_name.lower()), None)
        
        has_contradictions = bool(primary_eval and len(primary_eval.get("contradictory_findings", [])) > 0)
        has_lower_evidence = bool(primary_eval and ranked_diffs and ranked_diffs[0]["evidence_score"] > primary_eval["evidence_score"] + 0.15)
        lacks_cardinal = bool(primary_eval and len(primary_eval.get("absent_expected_findings", [])) > 0 and len(primary_eval.get("supporting_findings", [])) <= 1)
        no_profile_match = bool(primary_eval is None and ranked_diffs and ranked_diffs[0]["evidence_score"] >= 0.35)

        if (has_contradictions or has_lower_evidence or lacks_cardinal or no_profile_match) and ranked_diffs and ranked_diffs[0]["condition"].lower() != primary_name.lower():
            primary_name = ranked_diffs[0]["condition"]
            primary_evidence_score = ranked_diffs[0]["evidence_score"]
            agreement_status = "clinical_evidence_arbitrated"
        elif not primary_eval and ranked_diffs:
            primary_evidence_score = ranked_diffs[0]["evidence_score"]
        else:
            primary_evidence_score = primary_eval["evidence_score"] if primary_eval else 0.50

        # 7. Assign Diagnostic Certainty Tier
        if has_lab_confirmation:
            certainty_flag = "confirmed_pattern"
            confidence_level = "high"
        elif primary_name in self.HIGH_RISK_INFECTIONS:
            certainty_flag = "suspected"
            confidence_level = "moderate" if llm_agreement else "low"
        elif primary_evidence_score >= 0.65 or agreement_status == "unanimous_llm_consensus":
            certainty_flag = "likely"
            confidence_level = "high"
        elif primary_evidence_score >= 0.35:
            certainty_flag = "possible"
            confidence_level = "moderate"
        else:
            certainty_flag = "possible"
            confidence_level = "low"

        # 8. Compile Provenance-Tracked Supporting, Contradicting Evidence & Missing Info
        supporting = []
        contradicting = []
        missing = []

        # Top candidate evidence
        if ranked_diffs:
            for s in ranked_diffs[0].get("supporting_findings", []):
                supporting.append(s["finding"] if isinstance(s, dict) else str(s))
            for c in ranked_diffs[0].get("contradictory_findings", []):
                contradicting.append(c["finding"] if isinstance(c, dict) else str(c))
            for m in ranked_diffs[0].get("missing_information", []):
                missing.append(m)

        # Fallback to general findings if empty
        if not supporting:
            for pos_f in cpr.positive_findings:
                supporting.append(f"Reported presence of {pos_f.finding.replace('_', ' ')}")
        if not contradicting:
            for neg_f in cpr.negative_findings:
                contradicting.append(f"Patient specifically denies {neg_f.finding.replace('_', ' ')}")

        if cpr.temporal.get("duration_days") is None and "Exact symptom duration in days" not in missing:
            missing.append("Exact symptom duration in days")
        if not patient_profile.get("age") and "Patient exact age" not in missing:
            missing.append("Patient exact age")

        return {
            "disease": primary_name,
            "condition": primary_name,
            "flag": certainty_flag,
            "diagnostic_confidence": confidence_level,
            "ml_confidence": top_ml_prob,
            "evidence_score": primary_evidence_score,
            "llm_agreement_status": agreement_status,
            "insufficient_information": False,
            "supporting_evidence": supporting,
            "contradicting_evidence": contradicting,
            "missing_information": missing,
            "contradictions_detected": cpr.contradictions_detected,
            "differential_diagnoses": ranked_diffs[:5],
            "cpr": cpr,
            "confidence_note": f"Diagnostic confidence: {confidence_level} ({agreement_status}). Evaluated via domain-general structured evidence model with anti-anchoring synthesis."
        }
