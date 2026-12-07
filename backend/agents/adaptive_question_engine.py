"""
AdaptiveQuestionEngine — Information-Driven Clinical Question Generator.

Selects 3 to 5 high-value discriminating questions based on:
1. Red-flag exclusion (highest priority)
2. Symptom family discrimination
3. Missing critical findings (e.g. fever status in body pain, onset speed in headache)
4. Structured answer schema (YES/NO, single choice, severity, duration)
"""

import os
import json
from typing import List, Dict, Any, Optional
from agents.evidence_model import ClinicalEvidence, FindingState


class AdaptiveQuestionEngine:
    """Dynamically generates and ranks symptom-specific clinical follow-up questions."""

    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        homecare_path = os.path.join(base_dir, "data", "homecare_conditions.json")
        self.homecare_conditions = {}
        if os.path.exists(homecare_path):
            with open(homecare_path, "r", encoding="utf-8") as f:
                self.homecare_conditions = json.load(f).get("conditions", {})

    def select_questions(
        self,
        evidence: ClinicalEvidence,
        candidate_differentials: List[Dict[str, Any]],
        max_questions: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Ranks candidate questions by clinical priority:
        Priority 1: Red-flag rule-outs
        Priority 2: Differential discrimination (e.g. fever vs exertion in body pain)
        Priority 3: Duration and severity clarification
        """
        raw_lower = evidence.raw_symptoms_text.lower()
        selected: List[Dict[str, Any]] = []
        seen_ids = set()

        # Identify symptom family
        is_headache = any(w in raw_lower for w in ["headache", "head pain", "forehead", "temple", "migraine"])
        is_cough = any(w in raw_lower for w in ["cough", "cold", "runny nose", "sneeze", "congestion", "phlegm"]) and not any(w in raw_lower for w in ["stool", "bowel", "constipat", "motion", "cramp", "lesion", "scale"])
        is_sore_throat = any(w in raw_lower for w in ["sore throat", "throat", "pharyngitis", "scratchy throat"])
        is_body_pain = any(w in raw_lower for w in ["body pain", "muscle soreness", "joint pain", "fatigue", "aches", "stiffness", "muscle pain", "body ache"])
        is_back_pain = any(w in raw_lower for w in ["back pain", "lower back", "lumbar", "back ache", "back strain", "spine"])
        is_diarrhea = any(w in raw_lower for w in ["diarrhea", "loose stool", "watery stool", "motions", "stomach upset"])
        is_reflux = any(w in raw_lower for w in ["acid", "reflux", "heartburn", "burning in stomach", "burping", "sour taste", "dyspepsia"])
        is_constipation = any(w in raw_lower for w in ["constipat", "hard stool", "straining", "bowel", "cramp", "cramps", "mucus in stool", "mucous", "passage", "blood clots", "internal bleeding", "stool"])
        is_ankle = any(w in raw_lower for w in ["ankle", "twisted foot", "sprain"])
        is_rash = any(w in raw_lower for w in ["rash", "itchy", "skin allergy", "hives", "red spots", "dermatitis", "lesion", "lesions", "scale", "scales", "dry scale", "patch", "scaling", "flaking", "peeling", "blister", "appearnce", "appearance", "plaque", "bump"])
        is_allergy_nasal = any(w in raw_lower for w in ["allergic rhinitis", "sneezing and itchy", "pollen", "dust allergy"])
        is_chest_wall = any(w in raw_lower for w in ["chest pain", "rib pain", "costochondritis", "chest soreness"])
        is_fever_primary = any(w in raw_lower for w in ["fever", "chills", "high temp", "temperature", "febrile", "hot"])

        candidate_families = []
        if is_body_pain:
            candidate_families.append("muscle_strain")
        if is_back_pain:
            candidate_families.append("lower_back_strain")
        if is_headache:
            candidate_families.append("tension_headache")
            candidate_families.append("sinus_headache")
        if is_cough:
            candidate_families.append("common_cold")
        if is_sore_throat:
            candidate_families.append("viral_pharyngitis")
        if is_diarrhea:
            candidate_families.append("mild_diarrhea")
        if is_allergy_nasal:
            candidate_families.append("allergic_rhinitis")
        if is_chest_wall:
            candidate_families.append("costochondritis")
        if is_reflux:
            candidate_families.append("mild_acid_reflux")
        if is_constipation:
            candidate_families.append("mild_constipation")
        if is_ankle:
            candidate_families.append("ankle_sprain_minor")
        if is_rash:
            candidate_families.append("contact_dermatitis")

        # Collect questions from matched condition families
        candidate_questions = []
        for fam in candidate_families:
            if fam in self.homecare_conditions:
                qs = self.homecare_conditions[fam].get("discriminating_questions", [])
                candidate_questions.extend(qs)

        # Rank questions
        for q in candidate_questions:
            qid = q.get("id")
            if qid in seen_ids:
                continue

            # Skip if evidence already explicitly answers this question
            if "fever" in qid and not evidence.is_unknown("fever"):
                continue

            score = 10
            # Boost red-flag screening questions
            if q.get("red_flag_value"):
                score += 50
            # Boost discriminating questions for ambiguous presentations
            if (is_body_pain or is_back_pain) and "trigger" in qid:
                score += 30
            if (is_body_pain or is_back_pain or is_headache or is_diarrhea) and "fever" in qid:
                score += 40
            if is_diarrhea and "blood" in qid:
                score += 50
            if is_sore_throat and "swallow" in qid:
                score += 45

            selected.append((score, q))
            seen_ids.add(qid)

        # Sort descending by score
        selected.sort(key=lambda x: -x[0])
        result_qs = [item[1] for item in selected[:max_questions]]

        # If no symptom-specific questions were found, provide safe standard triage questions
        if not result_qs:
            result_qs = [
                {
                    "id": "q_generic_fever",
                    "text": "Do you currently have a measured fever or chills?",
                    "type": "YES_NO",
                    "options": ["No", "Yes, measured fever"],
                    "exclusion_option": "Yes, measured fever"
                },
                {
                    "id": "q_generic_onset",
                    "text": "How did these symptoms begin?",
                    "type": "SINGLE_CHOICE",
                    "options": ["Gradually over a few days", "Suddenly after physical activity", "Abruptly without known cause"]
                },
                {
                    "id": "q_generic_severity",
                    "text": "How severe is your discomfort overall?",
                    "type": "SEVERITY_SCALE",
                    "options": ["Mild — noticeable but does not stop daily tasks", "Moderate — interferes with some activities", "Severe — cannot perform daily activities"]
                },
                {
                    "id": "q_generic_duration",
                    "text": "How long have you experienced these symptoms?",
                    "type": "DURATION_SELECTOR",
                    "options": ["Less than 24 hours", "1 to 3 days", "4 to 7 days", "More than 7 days"]
                }
            ]

        return result_qs

    def apply_answers(self, evidence: ClinicalEvidence, answers: Dict[str, Any]) -> ClinicalEvidence:
        """
        Updates evidence states based on structured answers provided by the patient.
        """
        for qid, ans in answers.items():
            ans_str = str(ans).strip().lower()

            # Fever answers
            if "fever" in qid:
                if any(pos in ans_str for pos in ["yes", "measured fever", "warmth"]):
                    evidence.set_finding("fever", FindingState.POSITIVE)
                elif any(neg in ans_str for neg in ["no", "no fever", "nil"]):
                    evidence.set_finding("fever", FindingState.NEGATIVE)

            # Exertion / physical activity trigger
            if "trigger" in qid or "strain" in qid:
                if any(pos in ans_str for pos in ["exercise", "physical", "lifting", "workout", "posture"]):
                    evidence.set_finding("physical_exertion_trigger", FindingState.POSITIVE)
                elif "no exertion" in ans_str:
                    evidence.set_finding("physical_exertion_trigger", FindingState.NEGATIVE)

            # Breathlessness / dyspnea
            if "breath" in qid:
                if "yes" in ans_str:
                    evidence.set_finding("breathing_difficulty", FindingState.POSITIVE)
                elif "no" in ans_str:
                    evidence.set_finding("breathing_difficulty", FindingState.NEGATIVE)

            # Dark urine
            if "urine" in qid:
                if any(pos in ans_str for pos in ["yes", "dark brown", "cola"]):
                    evidence.set_finding("dark_urine", FindingState.POSITIVE)
                elif "no" in ans_str:
                    evidence.set_finding("dark_urine", FindingState.NEGATIVE)

            # Palpation tenderness
            if "palpation" in qid or "costo" in qid:
                if any(pos in ans_str for pos in ["yes", "pressing"]):
                    evidence.set_finding("palpation_tenderness", FindingState.POSITIVE)
                elif "no" in ans_str:
                    evidence.set_finding("palpation_tenderness", FindingState.NEGATIVE)

            # Blood in stool / diarrhea
            if "blood" in qid or "stool" in qid:
                if any(pos in ans_str for pos in ["yes", "visible blood", "black stool"]):
                    evidence.set_finding("rectal_bleeding", FindingState.POSITIVE)
                elif "no" in ans_str:
                    evidence.set_finding("rectal_bleeding", FindingState.NEGATIVE)

            # Back pain radiation
            if "back_radiation" in qid or "radiation" in qid:
                if any(pos in ans_str for pos in ["yes", "shooting down leg", "past knee"]):
                    evidence.set_finding("sciatica_radiation", FindingState.POSITIVE)
                elif "no" in ans_str:
                    evidence.set_finding("sciatica_radiation", FindingState.NEGATIVE)

            # Throat airway / swallowing
            if "throat" in qid or "swallow" in qid:
                if any(pos in ans_str for pos in ["struggling", "cannot swallow", "drooling"]):
                    evidence.set_finding("severe_dysphagia", FindingState.POSITIVE)
                elif any(neg in ans_str for neg in ["yes, i can swallow", "normal"]):
                    evidence.set_finding("severe_dysphagia", FindingState.NEGATIVE)

            # Duration answers
            if "duration" in qid:
                if "< 6 hours" in ans_str or "< 24 hours" in ans_str or "< 1 day" in ans_str or "today" in ans_str:
                    evidence.duration_days = 0.5
                elif "1 to 3 days" in ans_str or "1 to 2 days" in ans_str:
                    evidence.duration_days = 2.0
                elif "4 to 7 days" in ans_str or "3 to 6 days" in ans_str or "6 to 24 hours" in ans_str:
                    evidence.duration_days = 5.0
                elif "more than 7 days" in ans_str or "more than 3 weeks" in ans_str or "more than 10 days" in ans_str:
                    evidence.duration_days = 10.0

            # Severity answers
            if "severity" in qid:
                if "mild" in ans_str:
                    evidence.severity = "mild"
                elif "moderate" in ans_str:
                    evidence.severity = "moderate"
                elif "severe" in ans_str:
                    evidence.severity = "severe"

        return evidence
