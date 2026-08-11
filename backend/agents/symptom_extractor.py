
import os
import re
import json
from typing import Optional
from dotenv import load_dotenv

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

load_dotenv()
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY")) if HAS_GROQ and os.getenv("GROQ_API_KEY") else None


class SymptomExtractor:

    def __init__(self):
        self.client = groq_client

    def extract(self, symptoms_text):
        if self.client:
            try:
                return self._extract_groq(symptoms_text)
            except Exception as e:
                print(f"Groq Symptom Extraction failed: {e}. Falling back to rule-based.")
                return self._extract_rule_based(symptoms_text)
        else:
            return self._extract_rule_based(symptoms_text)

    def _extract_groq(self, text):
        prompt = f"""You are a clinical AI agent. Extract patient symptoms and intensity into JSON format.

Patient Symptoms Text: "{text}"

Output JSON matching this exact structure:
{{
  "fever": true|false,
  "cough": true|false,
  "chest_pain": true|false,
  "breathing_difficulty": true|false,
  "fatigue": true|false,
  "headache": true|false,
  "sore_throat": true|false,
  "runny_nose": true|false,
  "vomiting": true|false,
  "bleeding": true|false,
  "abdominal_pain": true|false,
  "dizziness": true|false,
  "diarrhea": true|false,
  "rash": true|false,
  "joint_pain": true|false,
  "nausea": true|false,
  "loss_of_appetite": true|false,
  "confusion": true|false,
  "back_pain": true|false,
  "swelling": true|false,
  "duration_days": number|null,
  "severity": "mild"|"moderate"|"severe"|"unknown"
}}"""

        response = self.client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You extract structured clinical symptoms from patient text. Output JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)

    NEGATION_WORDS = ("no ", "not ", "without ", "denies ", "denied ", "negative for ", "absence of ")

    def _is_negated(self, text: str, keyword: str, window: int = 4) -> bool:
        idx = text.find(keyword)
        if idx == -1:
            return False
        preceding = text[:idx].split()[-window:]
        preceding_str = " ".join(preceding) + " "
        return any(neg in preceding_str for neg in self.NEGATION_WORDS)

    def _mark(self, structured: dict, text: str, field: str, keywords: tuple) -> None:
        for kw in keywords:
            if kw in text and not self._is_negated(text, kw):
                structured[field] = True
                break

    def _extract_rule_based(self, symptoms_text):
        text = str(symptoms_text).lower()
        structured: dict[str, bool | str | int | None] = {
            "fever": False,
            "cough": False,
            "chest_pain": False,
            "breathing_difficulty": False,
            "fatigue": False,
            "headache": False,
            "sore_throat": False,
            "runny_nose": False,
            "vomiting": False,
            "bleeding": False,
            "abdominal_pain": False,
            "dizziness": False,
            "diarrhea": False,
            "rash": False,
            "joint_pain": False,
            "nausea": False,
            "loss_of_appetite": False,
            "confusion": False,
            "back_pain": False,
            "swelling": False,
            "duration_days": None,
            "severity": "unknown"
        }

        self._mark(structured, text, "fever", ("fever", "pyrexia", "temperature", "hot", "chills", "காய்ச்சல்", "बुखार"))
        self._mark(structured, text, "cough", ("cough", "coughing", "இருமல்", "खांसी"))
        self._mark(structured, text, "chest_pain", ("chest pain", "pain in chest", "pain in my left chest", "left chest", "chest tightness", "chest pressure", "chest discomfort", "rib pain", "costochondritis", "chest ache", "heart pain", "நெஞ்சு வலி", "छाती में दर्द"))
        self._mark(structured, text, "breathing_difficulty", ("breath", "dyspnea", "shortness of breath", "gasping", "hard to breathe", "cannot breathe", "can't breathe", "suffocating"))
        self._mark(structured, text, "fatigue", ("fatigue", "weakness", "tired", "exhausted", "lethargy"))
        self._mark(structured, text, "headache", ("headache", "head ache", "head pain", "migraine", "throbbing head", "தலைவலி", "सिरदर्द"))
        self._mark(structured, text, "sore_throat", ("sore throat", "throat pain", "throat irritation"))
        self._mark(structured, text, "runny_nose", ("runny nose", "nasal congestion", "sneezing", "cold", "சளி", "जुकाम"))
        self._mark(structured, text, "vomiting", ("vomiting", "vomit", "throw up", "puke"))
        self._mark(structured, text, "bleeding", ("bleeding", "blood", "hemorrhage", "petechiae"))
        self._mark(structured, text, "abdominal_pain", ("abdomen", "abdominal", "stomach ache", "stomach pain", "belly pain", "gut pain", "gastric pain", "cramp", "வயிறு வலி", "पेट दर्द"))
        self._mark(structured, text, "dizziness", ("dizzy", "dizziness", "vertigo", "spinning", "head spinning", "தலைச்சுற்றல்", "चक्कर"))
        self._mark(structured, text, "diarrhea", ("diarrhea", "diarrhoea", "loose stools", "loose motion"))
        self._mark(structured, text, "rash", ("rash", "skin rash", "spots", "hives", "urticaria"))
        self._mark(structured, text, "joint_pain", ("joint pain", "joint ache", "arthralgia", "bone pain", "knee pain"))
        self._mark(structured, text, "nausea", ("nausea", "nauseated", "feel sick"))
        
        if any(kw in text for kw in ("no appetite", "loss of appetite", "not eating", "anorexia")):
            structured["loss_of_appetite"] = True

        self._mark(structured, text, "confusion", ("confused", "confusion", "disoriented", "altered"))
        self._mark(structured, text, "back_pain", ("back pain", "lower back", "backache", "lumbar", "sciatica", "முதுகு வலி", "पीठ दर्द"))
        self._mark(structured, text, "swelling", ("swelling", "swollen", "edema", "oedema"))

        match = re.search(r"(\d+)\s*day", text)
        if match: structured["duration_days"] = int(match.group(1))

        # Check severity / intensity keywords used by patients
        if any(kw in text for kw in ("severe", "sever", "extreme", "unbearable", "intense", "terrible", "excruciating", "excessive", "worst", "crushing", "acute", "heavy", "bad")):
            structured["severity"] = "severe"
        elif any(kw in text for kw in ("moderate", "more", "moe", "increasing", "getting worse", "worsening", "persistent", "frequent")):
            structured["severity"] = "moderate"
        elif any(kw in text for kw in ("mild", "slight", "minor", "small", "low")):
            structured["severity"] = "mild"

        return structured