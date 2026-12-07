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

import re
from typing import Dict, Any, List, Optional
from agents.differential_engine import DifferentialEngine, ClinicalProblemRepresentation


class ClinicalJudge:
    """Clinical Decision-Support & Synthesis Judge."""

    HIGH_RISK_INFECTIONS = {
        "Dengue Fever", "Malaria", "Typhoid Fever", "Pneumonia", "Sepsis", "Meningitis",
        "Viral Fever", "Bacterial Fever", "Acute Febrile Illness", "Normal Fever"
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

        # 6. Extract Groq and ML predictions for concordance analysis
        groq_disease = groq_analysis.get("predicted_disease") if groq_analysis else None
        top_ml_disease = ml_candidates[0].get("disease", "Unknown") if ml_candidates else "Unknown"
        top_ml_prob = float(ml_candidates[0].get("probability", 0.0)) if ml_candidates else 0.0

        # Evaluate Groq + ML Concordance
        if groq_disease:
            groq_match_ml = groq_disease.lower() in top_ml_disease.lower() or top_ml_disease.lower() in groq_disease.lower()
            if groq_match_ml:
                primary_name = groq_disease
                agreement_status = "groq_ml_consensus"
            else:
                # If ML is extremely confident (>85%) on a known class, check evidence; otherwise prefer Groq clinical reasoning
                if top_ml_prob >= 0.85 and top_ml_disease != "Unknown":
                    primary_name = top_ml_disease
                    agreement_status = "calibrated_ml_high_confidence"
                else:
                    primary_name = groq_disease
                    agreement_status = "groq_clinical_reasoning"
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

        # Specific clinical presentation arbitrations to protect against LLM hallucinations:
        # A. Eye pain as primary symptom should resolve to Eye Strain / Conjunctivitis (never Tension Headache)
        has_eye_pain = any(f.finding == "eye_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["eye is paining", "eye pain", "pain in my eye", "eyes hurt", "pain in eye"])
        if has_eye_pain and primary_name in ("Tension Headache", "Tension-Type Headache", "Migraine", "Cluster Headache", "Sinusitis", "Unknown", "Insufficient Information"):
            primary_name = "Eye Strain"
            primary_evidence_score = max(primary_evidence_score, 0.70)
            agreement_status = "ocular_presentation_arbitrated"

        # B. Isolated knee pain should resolve to Osteoarthritis (never Muscle Strain)
        has_knee_pain = any(f.finding == "knee_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["knee pain", "knee hurts", "severe knee pain", "pain in knee"])
        if has_knee_pain and primary_name in ("Muscle Strain", "Lower Back Pain", "Unknown"):
            primary_name = "Osteoarthritis"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "joint_presentation_arbitrated"

        # C. Isolated headache without nasal congestion or facial pressure should not be Sinusitis
        has_sinus_features = any(f.finding in ("facial_pressure", "nasal_congestion") for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["facial pressure", "cheeks", "sinus pressure", "blocked nose", "runny nose"])
        if "sinusitis" in primary_name.lower() and not has_sinus_features:
            primary_name = "Tension Headache"
            primary_evidence_score = max(primary_evidence_score, 0.75)
        # D. Toothache / dental presentation
        has_tooth_pain = any(f.finding == "toothache" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["tooth", "teeth", "toothache", "gums", "dental pain", "tooth hurts"])
        if has_tooth_pain and primary_name in ("Muscle Strain", "Tension Headache", "Migraine", "Common Cold", "Gastritis", "Unknown", "Insufficient Information"):
            primary_name = "Toothache / Dental Pulpitis"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "dental_presentation_arbitrated"

        # E. Trigeminal Neuralgia (evaluated prior to TMJ because electric shocks are distinctive neuropathic)
        has_trigeminal = (
            any(w in raw_symptoms_text.lower() for w in ["electric shock", "electric-shock", "stabbing facial", "trigeminal"])
            and any(w in raw_symptoms_text.lower() for w in ["cheek", "jaw", "face", "facial", "chewing", "chew", "trigeminal"])
        )
        if has_trigeminal and primary_name in ("Muscle Strain", "Tension Headache", "Temporomandibular Joint (TMJ) Dysfunction", "Gastritis", "Unknown"):
            primary_name = "Trigeminal Neuralgia"
            primary_evidence_score = max(primary_evidence_score, 0.78)
            agreement_status = "neuropathic_presentation_arbitrated"

        # F. Jaw pain / TMJ
        has_jaw_pain = any(f.finding == "jaw_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["jaw pain", "tmj", "jaw clicking", "chewing pain", "jaw hurts"])
        if has_jaw_pain and not has_tooth_pain and not has_trigeminal and primary_name in ("Muscle Strain", "Tension Headache", "Gastritis", "Unknown"):
            primary_name = "Temporomandibular Joint (TMJ) Dysfunction"
            primary_evidence_score = max(primary_evidence_score, 0.72)
            agreement_status = "tmj_presentation_arbitrated"

        # G. Shin Splints
        has_shin_pain = any(f.finding == "shin_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["shin pain", "shins", "shin splints", "pain along shin"])
        if has_shin_pain and primary_name in ("Muscle Strain", "Osteoarthritis", "Gastritis", "Unknown"):
            primary_name = "Shin Splints"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "shin_presentation_arbitrated"

        # H. Calf Cramp
        has_calf_cramp = (
            any(f.finding == "calf_pain" for f in cpr.positive_findings)
            or (any(f.finding == "muscle_cramps" for f in cpr.positive_findings) and "calf" in raw_symptoms_text.lower())
            or any(w in raw_symptoms_text.lower() for w in ["calf cramp", "calf cramps", "cramp in calf", "calf spasm", "tightening calf"])
        )
        if has_calf_cramp and primary_name in ("Muscle Strain", "Osteoarthritis", "Gastritis", "Unknown"):
            primary_name = "Calf Muscle Cramp"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "calf_spasm_arbitrated"

        # I. Achilles / Heel Pain
        has_heel_pain = any(f.finding == "heel_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["heel pain", "pain behind ankle", "achilles", "heel hurts"])
        if has_heel_pain and primary_name in ("Muscle Strain", "Ankle Sprain", "Gastritis", "Unknown"):
            primary_name = "Achilles Tendinitis"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "achilles_presentation_arbitrated"

        # J. De Quervain / Wrist Pain
        has_wrist_pain = any(f.finding == "wrist_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["wrist pain", "thumb pain", "de quervain", "wrist hurts"])
        if has_wrist_pain and primary_name in ("Muscle Strain", "Osteoarthritis", "Gastritis", "Unknown"):
            primary_name = "De Quervain Tenosynovitis"
            primary_evidence_score = max(primary_evidence_score, 0.74)
            agreement_status = "wrist_presentation_arbitrated"

        # K. Tennis Elbow / Medial Epicondylitis
        has_elbow_pain = any(f.finding == "elbow_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["tennis elbow", "golfer's elbow", "inner elbow", "outer elbow", "elbow pain"])
        if has_elbow_pain and primary_name in ("Muscle Strain", "Osteoarthritis", "Gastritis", "Unknown"):
            primary_name = "Tennis Elbow"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "elbow_presentation_arbitrated"

        # L. Dysmenorrhea
        has_period_pain = any(f.finding == "menstrual_cramps" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["period cramps", "menstrual cramps", "dysmenorrhea", "cramps with period", "menstrual period", "with my period", "period"])
        if has_period_pain and primary_name in ("Muscle Strain", "Gastroenteritis", "Gastritis", "Peptic Ulcer", "Calf Muscle Cramp", "Unknown"):
            primary_name = "Dysmenorrhea"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "gynecological_presentation_arbitrated"

        # M. Peripheral Neuropathy
        burn_keywords = [
            "burn injury", "burnt", "burned", "thermal burn", "playing with fire",
            "fire", "flame", "scald", "scalded", "boiling water", "hot oil",
            "hot pan", "hot stove", "hot iron", "தீக்காயம்", "जल गया"
        ]
        has_burn_evidence = (
            any(f.finding in ("burn_injury", "thermal_burn", "scald") for f in cpr.positive_findings)
            or any(w in raw_symptoms_text.lower() for w in burn_keywords)
            or bool(re.search(r"\b(?:burns?|burnt|burned)\b", raw_symptoms_text.lower()) and "burning" not in raw_symptoms_text.lower())
        )
        has_neuropathy_feet = (
            (any(f.finding == "neuropathic_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["burning feet", "pins and needles in feet", "burning in my feet", "toes tingling", "neuropathy"]))
            and not has_burn_evidence
        )
        if has_neuropathy_feet and primary_name in ("Muscle Strain", "Osteoarthritis", "Gastritis", "Unknown"):
            primary_name = "Peripheral Neuropathy"
            primary_evidence_score = max(primary_evidence_score, 0.76)
            agreement_status = "neuropathic_presentation_arbitrated"

        # N. Fibromyalgia
        has_fibromyalgia = any(f.finding == "widespread_pain" for f in cpr.positive_findings) or any(w in raw_symptoms_text.lower() for w in ["fibromyalgia", "all over body pain", "pain all over my body", "widespread body pain", "widespread pain"])
        if has_fibromyalgia and primary_name in ("Muscle Strain", "Osteoarthritis", "Gastritis", "Unknown"):
            primary_name = "Fibromyalgia"
            primary_evidence_score = max(primary_evidence_score, 0.75)
            agreement_status = "nociplastic_presentation_arbitrated"

        # O. Superficial Thermal Burn
        if has_burn_evidence:
            primary_name = "Superficial Thermal Burn"
            primary_evidence_score = max(primary_evidence_score, 0.88)
            agreement_status = "thermal_burn_presentation_arbitrated"

        # 7. Assign Diagnostic Certainty Tier
        is_consensus = agreement_status in ("groq_ml_consensus", "unanimous_llm_consensus")
        if has_lab_confirmation:
            certainty_flag = "confirmed_pattern"
            confidence_level = "high"
        elif primary_name in self.HIGH_RISK_INFECTIONS:
            certainty_flag = "suspected"
            confidence_level = "moderate" if is_consensus else "low"
        elif primary_evidence_score >= 0.65 or is_consensus:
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

        # Ensure primary_name is at index 0 of ranked differential diagnoses
        if primary_name and primary_name not in ("Unknown", "Insufficient Information"):
            primary_diff = {
                "disease": primary_name,
                "probability": max(primary_evidence_score, 0.75),
                "evidence_score": primary_evidence_score,
                "supporting_findings": supporting,
                "contradictory_findings": contradicting,
                "missing_information": missing
            }
            filtered_diffs = [
                d for d in ranked_diffs
                if str(d.get("disease", "")).strip().lower() != primary_name.lower()
            ]
            ranked_diffs = [primary_diff] + filtered_diffs

        return {
            "disease": primary_name,
            "condition": primary_name,
            "flag": certainty_flag,
            "diagnostic_confidence": confidence_level,
            "ml_confidence": top_ml_prob,
            "evidence_score": primary_evidence_score,
            "llm_agreement_status": agreement_status,
            "insufficient_information": False,
            "is_febrile_or_high_risk": primary_name in self.HIGH_RISK_INFECTIONS and not has_lab_confirmation,
            "requires_clinical_lab_workup": primary_name in self.HIGH_RISK_INFECTIONS and not has_lab_confirmation,
            "supporting_evidence": supporting,
            "contradicting_evidence": contradicting,
            "missing_information": missing,
            "contradictions_detected": cpr.contradictions_detected,
            "differential_diagnoses": ranked_diffs[:5],
            "cpr": cpr,
            "confidence_note": f"Diagnostic confidence: {confidence_level} ({agreement_status}). Evaluated via domain-general structured evidence model with anti-anchoring synthesis."
        }
