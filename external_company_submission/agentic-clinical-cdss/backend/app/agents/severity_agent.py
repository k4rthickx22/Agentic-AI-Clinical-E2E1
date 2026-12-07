"""
I. Severity Agent (severity assessment)

Rule-based score 0-100. Combines seven signals:
  1. General symptom presence (baseline -- the patient IS reporting an illness)
  2. Reported duration (longer duration = more points)
  3. Reported numeric temperature (parsed value, not just the word "fever")
  4. Symptom intensity language ("severe", etc.)
  5. Cardiac/respiratory red flags
  6. Bleeding/hemorrhagic red flags
  7. Altered consciousness/neurological red flags
  8. Age + selected high-risk comorbidities

Bands: LOW < 35, MODERATE 35-59, HIGH >= 60.
These are preliminary prototype triage thresholds, not validated
clinical severity scores.
"""
import re

from app.agents.vitals_parser import parse_max_temperature_f

GENERAL_SYMPTOM_KEYWORDS = [
    "fever", "pain", "ache", "aching", "cough", "cold", "sore throat", "vomit",
    "vomiting", "nausea", "diarrhea", "dysentery", "disentry", "rash", "infection",
    "weakness", "fatigue", "tired", "headache", "migraine", "dizzy", "dizziness",
    "cramp", "swelling", "itch", "burning",
]
INTENSITY_KEYWORDS = ["severe", "intense", "excruciating", "unbearable", "worst", "very high"]
CARDIO_RESP_KEYWORDS = [
    "chest pain", "shortness of breath", "breathless", "wheeze", "wheezing",
    "palpitations", "rapid heartbeat", "difficulty breathing",
]
BLEEDING_KEYWORDS = [
    "bleeding", "blood in stool", "blood in urine", "hemoptysis", "coughing blood",
    "nosebleed", "bloody", "blood in", "dysentery", "disentry",
]
CONSCIOUSNESS_KEYWORDS = ["confusion", "disoriented", "fainting", "unconscious", "drowsy", "altered consciousness"]
HIGH_RISK_COMORBIDITIES = ["diabetes", "hypertension", "asthma", "copd", "heart disease", "kidney disease", "immunocompromised"]

DURATION_PATTERN = re.compile(r"(\d+)\s*(day|days|week|weeks|month|months)")


def _keyword_score(text: str, keywords: list, weight: int) -> int:
    return weight if any(k in text for k in keywords) else 0


def _duration_score(text: str) -> int:
    match = DURATION_PATTERN.search(text)
    if not match:
        return 0
    n = int(match.group(1))
    unit = match.group(2)
    days = n * 30 if "month" in unit else n * 7 if "week" in unit else n
    if days >= 14:
        return 15
    if days >= 7:
        return 10
    if days >= 3:
        return 6
    return 0


def _temperature_score(temp_f: float | None) -> int:
    """
    Clinical fever bands (Fahrenheit):
      < 100.4          not a fever
      100.4 - 102.9     fever
      103 - 104.9       high fever
      >= 105            hyperpyrexia -- medical emergency, brain-injury risk
    """
    if temp_f is None:
        return 0
    if temp_f >= 105:
        return 45
    if temp_f >= 103:
        return 28
    if temp_f >= 100.4:
        return 15
    return 0


def assess_severity(patient_ctx: dict) -> dict:
    text = patient_ctx["symptom_text"]
    age = patient_ctx.get("age")
    conditions = patient_ctx.get("pre_existing_conditions", [])

    breakdown = {}

    temp_f = parse_max_temperature_f(text)

    breakdown["general_symptom_presence"] = _keyword_score(text, GENERAL_SYMPTOM_KEYWORDS, 8)
    breakdown["reported_duration"] = _duration_score(text)
    breakdown["reported_temperature"] = _temperature_score(temp_f)
    breakdown["symptom_intensity"] = _keyword_score(text, INTENSITY_KEYWORDS, 15)
    breakdown["cardiac_respiratory"] = _keyword_score(text, CARDIO_RESP_KEYWORDS, 40)
    breakdown["bleeding"] = _keyword_score(text, BLEEDING_KEYWORDS, 20)
    breakdown["altered_consciousness"] = _keyword_score(text, CONSCIOUSNESS_KEYWORDS, 30)

    age_comorbid_score = 0
    if age is not None and (age < 5 or age > 65):
        age_comorbid_score += 10
    if any(any(hc in c for hc in HIGH_RISK_COMORBIDITIES) for c in conditions):
        age_comorbid_score += 10
    breakdown["age_and_comorbidities"] = min(age_comorbid_score, 20)

    score = min(sum(breakdown.values()), 100)

    if score < 35:
        band = "LOW"
    elif score < 60:
        band = "MODERATE"
    else:
        band = "HIGH"

    result = {
        "score": score,
        "band": band,
        "breakdown": breakdown,
        "disclaimer": "Preliminary prototype triage score; not a validated clinical severity index.",
    }
    if temp_f is not None:
        result["reported_temperature_f"] = round(temp_f, 1)
    return result
