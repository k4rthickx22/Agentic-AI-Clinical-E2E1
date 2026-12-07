import os
import re
import json
from typing import Any, Optional, Dict
from dotenv import load_dotenv

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    Groq = None  # type: ignore
    HAS_GROQ = False

load_dotenv()
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY")) if HAS_GROQ and os.getenv("GROQ_API_KEY") and Groq is not None else None


class SymptomExtractor:
    """
    SymptomExtractor parses natural, everyday patient symptom descriptions,
    colloquialisms, multi-language idioms (English, Tamil, Hindi), duration,
    intensity, timing triggers, and home-observable measurements (Temp, BP, SpO2, Pulse, Glucose).
    """

    def __init__(self):
        self.client = groq_client

    def extract(self, symptoms_text: str) -> Dict[str, Any]:
        # Fast path rule-based extraction
        res = self._extract_rule_based(symptoms_text)
        has_any_symptom = any(val is True for key, val in res.items() if isinstance(val, bool))
        if not has_any_symptom and self.client and len(str(symptoms_text).strip()) > 3:
            try:
                groq_res = self._extract_groq(symptoms_text)
                if groq_res:
                    res.update(groq_res)
                    return res
            except Exception as e:
                print(f"Groq Symptom Extraction failed: {e}. Falling back to rule-based.")
        return res

    def _extract_groq(self, text: str) -> Optional[Dict[str, Any]]:
        if not self.client:
            return None

        prompt = f"""You are a clinical AI agent. Extract patient symptoms, intensity, and home measurements into JSON format.

CRITICAL NEGATION RULE:
If the patient states they DO NOT have a symptom (e.g. "no fever", "I don't have a cough", "denies chest pain", "no vomiting", "without shortness of breath"), you MUST set that field to FALSE.
NEVER set a symptom to true if it is negated or denied by the patient.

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
  "heartburn": true|false,
  "palpitations": true|false,
  "constipation": true|false,
  "duration_days": number|null,
  "severity": "mild"|"moderate"|"severe"|"unknown"
}}"""

        from services.llm_provider import llm_provider
        return llm_provider.generate_json(
            prompt=prompt,
            system_prompt="You extract structured clinical symptoms from patient text. Output JSON only."
        )

    NEGATION_WORDS = (
        "no ", "not ", "without ", "denies ", "denied ", "negative for ",
        "absence of ", "free of ", "don't have ", "dont have ", "never had ",
        "haven't got ", "havent got ", "no sign of ", "zero "
    )

    def _is_negated(self, text: str, keyword: str, window: int = 4) -> bool:
        idx = text.find(keyword)
        if idx == -1:
            return False
        preceding = text[:idx]
        # Clause boundaries terminate negation scope
        last_boundary = max(
            preceding.rfind(","), preceding.rfind(";"), preceding.rfind("."),
            preceding.rfind(" but "), preceding.rfind(" reports "), preceding.rfind(" however "), preceding.rfind(" and ")
        )
        if last_boundary != -1:
            preceding = preceding[last_boundary:]
        preceding_words = preceding.split()[-window:]
        preceding_str = " " + " ".join(preceding_words) + " "
        return any(neg in preceding_str for neg in self.NEGATION_WORDS)

    def _mark(self, structured: dict, text: str, field: str, keywords: tuple) -> None:
        for kw in keywords:
            if kw in text:
                if self._is_negated(text, kw):
                    structured[field] = False
                    if "negative_symptoms" in structured and field not in structured["negative_symptoms"]:
                        structured["negative_symptoms"].append(field)
                    break
                else:
                    structured[field] = True
                    if "positive_symptoms" in structured and field not in structured["positive_symptoms"]:
                        structured["positive_symptoms"].append(field)
                    break
                    break

    def _extract_rule_based(self, symptoms_text: str) -> Dict[str, Any]:
        text = str(symptoms_text).lower()
        structured: Dict[str, Any] = {
            # Core Vital Symptoms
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
            "body_pain": False,
            "weakness": False,
            "facial_pressure": False,
            "retro_orbital_pain": False,
            "chills": False,
            "sweating": False,
            "dysuria": False,
            "nausea": False,
            "loss_of_appetite": False,
            "confusion": False,
            "back_pain": False,
            "swelling": False,

            # Extended Everyday Home Symptoms
            "subjective_fever": False,
            "heartburn": False,
            "dyspepsia": False,
            "palpitations": False,
            "constipation": False,
            "bloating": False,
            "insomnia": False,
            "urinary_frequency": False,
            "excessive_thirst": False,
            "dry_eyes": False,
            "eye_pain": False,
            "knee_pain": False,
            "ear_pain": False,
            "tinnitus": False,
            "mouth_ulcers": False,
            "muscle_cramps": False,
            "leg_pain": False,
            "anxiety": False,
            "skin_itching": False,
            "wheezing": False,
            "burn_injury": False,
            "thermal_burn": False,
            "scald": False,
            "blister": False,

            # Comprehensive Pain Taxonomy Fields
            "toothache": False,
            "jaw_pain": False,
            "facial_pain": False,
            "shoulder_pain": False,
            "elbow_pain": False,
            "wrist_pain": False,
            "hip_pain": False,
            "buttock_pain": False,
            "flank_pain": False,
            "tailbone_pain": False,
            "shin_pain": False,
            "calf_pain": False,
            "heel_pain": False,
            "foot_pain": False,
            "menstrual_cramps": False,
            "widespread_pain": False,
            "neuropathic_pain": False,
            "pain_sensations": [],
            "pain_locations": [],
            "pain_sub_sites": [],
            "pain_mechanism": "nociceptive_somatic",
            "pain_chronicity": "acute",

            # Quantitative Measurements
            "home_measurements": {},
            "duration_days": None,
            "duration_text": None,
            "timing_triggers": [],
            "anatomical_locations": [],
            "severity": "unknown",
            "positive_symptoms": [],
            "negative_symptoms": [],
        }

        # -------------------------------------------------------------
        # 1. FEVER & TEMPERATURE
        # -------------------------------------------------------------
        self._mark(structured, text, "fever", (
            "fever", "pyrexia", "running a temperature", "high temperature", "காய்ச்சல்", "बुखार"
        ))
        self._mark(structured, text, "subjective_fever", (
            "feel hot", "body feels hot", "feeling hot", "burning up", "feverish", "feeling warm", "hot to touch"
        ))
        self._mark(structured, text, "chills", ("chills", "rigor", "rigors", "shivering", "shiver", "teeth chattering", "feel cold even though"))
        self._mark(structured, text, "sweating", ("sweat", "sweating", "diaphoresis", "night sweats", "profuse sweating", "sweating at night", "sweating more"))

        # -------------------------------------------------------------
        # 2. RESPIRATORY & THROAT
        # -------------------------------------------------------------
        self._mark(structured, text, "cough", ("cough", "coughing", "dry cough", "mucus in chest", "chest congestion", "phlegm", "sputum", "tickle in throat", "இருமல்", "खांसी"))
        self._mark(structured, text, "breathing_difficulty", (
            "breath", "dyspnea", "shortness of breath", "gasping", "hard to breathe", "cannot breathe",
            "can't breathe", "suffocating", "breathless", "tightness when breathing", "out of breath"
        ))
        self._mark(structured, text, "wheezing", ("wheez", "whistling sound", "expiratory wheeze", "bronchospasm"))
        self._mark(structured, text, "sore_throat", (
            "sore throat", "throat pain", "throat irritation", "painful swallowing", "scratchy throat",
            "throat feels swollen", "lump-like feeling in my throat", "lump in throat", "hoarse", "mucus in throat", "tonsil"
        ))
        # 2b. Runny nose & Nasal Symptoms (guarded against thermal sensitivity like 'sensitivity to cold')
        runny_nose_kws = [
            "runny nose", "nasal congestion", "sneezing", "sneeze", "rhinorrhea", "blocked nose",
            "nose is blocked", "nose is slightly blocked", "nose blocked", "itchy nose", "mucus running down", "post nasal drip", "post-nasal", "exposed to dust", "சளி", "जुकाम"
        ]
        if any(w in text for w in ("common cold", "have a cold", "caught a cold", "having a cold", "head cold")):
            runny_nose_kws.append("cold")
        elif re.search(r"\bcold\b", text):
            if not re.search(r"(?:sensitiv\w+|intoleran\w+|react\w+|feel\w*|exposed to|allergic to)\s+(?:to\s+)?cold", text) and \
               not re.search(r"cold\s+(?:water|drink|drinks|food|air|weather|breeze|temperature|hands|feet|sweat)", text):
                runny_nose_kws.append("cold")
        self._mark(structured, text, "runny_nose", tuple(runny_nose_kws))
        self._mark(structured, text, "sneezing", ("sneezing", "sneeze", "sneezes"))
        # Flexible post-nasal mucus drainage matching
        if re.search(r"mucus\s+(?:running|draining|dripping|going)\s+down\s+(?:my\s+|the\s+)?throat", text) or any(kw in text for kw in ("mucus in the back of my throat", "mucus in my throat", "mucus in the throat", "draining down my throat", "draining down the throat", "post nasal mucus", "post nasal drip", "post-nasal")):
            if not self._is_negated(text, "mucus") and not self._is_negated(text, "draining"):
                structured["runny_nose"] = True
                if "runny_nose" not in structured["positive_symptoms"]:
                    structured["positive_symptoms"].append("runny_nose")
        self._mark(structured, text, "facial_pressure", (
            "facial pressure", "facial pain", "sinus pressure", "forehead pressure", "pressure in cheeks",
            "fullness in face", "cheek tenderness", "cheekbone pain", "maxillary pressure", "cheeks feel slightly tender", "cheeks feel tender", "cheeks are tender"
        ))

        # -------------------------------------------------------------
        # 3. CHEST & CARDIOLOGY
        # -------------------------------------------------------------
        self._mark(structured, text, "chest_pain", (
            "chest pain", "pain in chest", "pain in my left chest", "left chest", "chest tightness",
            "chest pressure", "chest discomfort", "rib pain", "costochondritis", "chest ache", "heart pain",
            "sternum", "crushing tightness", "நெஞ்சு வலி", "छाती में दर्द"
        ))
        self._mark(structured, text, "palpitations", (
            "palpitation", "heart beating fast", "heart racing", "heart beats fast", "heart skip a beat",
            "fluttering in chest", "rapid pulse", "racing pulse", "pounding heart"
        ))

        # -------------------------------------------------------------
        # 4. GASTROINTESTINAL & ABDOMEN
        # -------------------------------------------------------------
        self._mark(structured, text, "abdominal_pain", (
            "abdomen", "abdominal", "stomach ache", "stomach pain", "belly pain", "gut pain",
            "gastric pain", "epigastric", "stomach discomfort", "stomach cramps", "abdominal cramp",
            "belly cramp", "tummy cramp", "tummy pain", "lower abdominal pain", "upper abdominal pain",
            "stomach has been", "stomach burning", "வயிறு வலி", "पेट दर्द"
        ))
        self._mark(structured, text, "heartburn", (
            "heartburn", "acid reflux", "stomach burning", "burning in my upper stomach", "burning and aching",
            "acid coming up", "sour taste", "burp", "burping", "belching", "indigestion", "acid taste", "waterbrash",
            "uncomfortable after eating", "uncomfortable after spicy", "discomfort after eating", "spicy food", "spicy meals"
        ))
        self._mark(structured, text, "dyspepsia", (
            "dyspepsia", "indigestion", "full quickly", "heavy after eating", "bloated after meals", "uncomfortable after eating", "spicy food"
        ))
        self._mark(structured, text, "nausea", ("nausea", "nauseated", "feel sick", "queasy", "feel like vomiting", "retching"))
        self._mark(structured, text, "vomiting", ("vomiting", "vomit", "throw up", "throwing up", "puke", "puking", "emesis"))
        self._mark(structured, text, "diarrhea", ("diarrhea", "diarrhoea", "loose stool", "loose motion", "watery stool", "watery diarrhea", "frequent motions"))
        self._mark(structured, text, "constipation", ("constipat", "hard stool", "not gone to the toilet", "cannot pass stool", "straining", "passing hard stool"))
        self._mark(structured, text, "bloating", ("bloat", "bloated", "gas", "full quickly after eating", "heavy after eating", "fullness after meals"))
        
        if any(kw in text for kw in ("no appetite", "loss of appetite", "lost my appetite", "don't feel like eating", "not eating", "anorexia")):
            structured["loss_of_appetite"] = True
            if "loss_of_appetite" not in structured["positive_symptoms"]:
                structured["positive_symptoms"].append("loss_of_appetite")

        # -------------------------------------------------------------
        # 5. NEUROLOGICAL & HEADACHE
        # -------------------------------------------------------------
        self._mark(structured, text, "headache", (
            "headache", "head ache", "head pain", "migraine", "throbbing head", "throbbing headache", "pain around my temples",
            "pain around my forehead", "pain at the back of my head", "pressure in my head", "heavy-headed", "side of my head",
            "rubber band", "tight band around head", "around my forehead", "தலைவலி", "सिरदर्द"
        ))
        self._mark(structured, text, "photophobia", (
            "sensitive to light", "sensitivity to light", "light sensitivity", "light sensitive", "photophobia", "bright light", "lights bother"
        ))
        self._mark(structured, text, "unilateral_headache", (
            "one side of my head", "right side of my head", "left side of my head", "one-sided headache", "one side of head"
        ))
        self._mark(structured, text, "dizziness", (
            "dizzy", "dizziness", "vertigo", "spinning", "head spinning", "spinning sensation", "unsteady",
            "off balance", "feel like i might faint", "lightheaded", "light-headed", "weak when i stand", "weak when standing", "dizzy when i stand", "தலைச்சுற்றல்", "चक्कर"
        ))
        self._mark(structured, text, "confusion", ("confused", "confusion", "disoriented", "altered mental", "difficulty remembering"))
        self._mark(structured, text, "retro_orbital_pain", ("behind eyes", "retro-orbital", "retroorbital", "eye socket", "pain behind the eyes", "eyes hurt when i have a headache"))
        self._mark(structured, text, "eye_pain", (
            "eye pain", "eye is paining", "pain in my eye", "eyes hurt", "eye hurts", "eyes are hurting",
            "pain in eye", "eye ache", "eyes are paining", "eyes aching", "sore eyes", "eye discomfort", "ocular pain", "pain in eyes"
        ))

        # -------------------------------------------------------------
        # 6. MUSCULOSKELETAL & FATIGUE
        # -------------------------------------------------------------
        self._mark(structured, text, "fatigue", (
            "fatigue", "tired", "exhausted", "lethargy", "malaise", "low energy", "feel weak",
            "tired after waking", "tired throughout the day", "sleepy all day", "weak when i stand"
        ))
        self._mark(structured, text, "weakness", (
            "weakness", "feel weak", "feeling weak", "extreme weakness", "very weak", "so weak", "no energy", "low energy"
        ))
        self._mark(structured, text, "body_pain", (
            "body pain", "body ache", "body aches", "bodyache", "bodyaches", "myalgia", "generalized ache",
            "generalized pain", "muscle pain", "aching all over", "whole body hurts", "body hurting", "உடல் வலி"
        ))
        self._mark(structured, text, "joint_pain", (
            "joint pain", "joint ache", "joints hurt", "joint hurt", "joints ache", "knee pain", "knees", "knee hurts", "knees hurt", "shoulder pain", "elbow pain", "hip pain",
            "ankle pain", "wrist pain", "stiff joint", "joint stiffness", "stiff in the morning", "arthralgia", "arthritis", "மூட்டு வலி", "जोड़ों का दर्द"
        ))
        self._mark(structured, text, "knee_pain", (
            "knee pain", "knee hurts", "knees hurt", "pain in my knee", "pain in knee", "knees ache", "severe knee pain", "knee aching"
        ))
        self._mark(structured, text, "leg_pain", (
            "legs ache", "leg ache", "legs hurt", "leg pain", "calf cramps", "calf pain", "aching legs", "pain in my legs", "feet hurt", "shin splints"
        ))
        self._mark(structured, text, "back_pain", ("back pain", "lower back", "backache", "lumbar", "sciatica", "back feels stiff", "முதுகு வலி", "पीठ दर्द"))
        cramp_kws = ["muscle cramp", "muscle cramps", "calf cramp", "calf cramps", "leg cramp", "leg cramps", "muscles twitch"]
        if "cramp" in text and not any(w in text for w in ["menstrual", "period", "stomach", "abdominal", "belly", "tummy", "gut"]):
            cramp_kws.append("cramp")
        self._mark(structured, text, "muscle_cramps", tuple(cramp_kws))
        self._mark(structured, text, "swelling", ("swelling", "swollen", "edema", "oedema", "ankle is slightly swollen", "joint swelling"))
        self._mark(structured, text, "twisted_ankle", ("twisted ankle", "rolled ankle", "sprained ankle", "ankle sprain", "twisted my ankle", "turned my ankle", "sprained my ankle"))
        self._mark(structured, text, "ankle_swelling", ("swollen ankle", "ankle swelling", "swelling in ankle", "ankle is swollen"))
        self._mark(structured, text, "neck_pain", ("neck pain", "neck hurts", "neck is stiff", "neck stiff", "stiff neck", "sore neck", "neck sore", "neck is sore", "hard to turn head", "difficult to turn head", "pain in neck", "neck ache"))
        self._mark(structured, text, "difficulty_bearing_weight", ("difficulty bearing weight", "cannot bear weight", "cannot walk on it", "hurts to walk on", "hard to put weight", "pain on weight bearing"))

        # -------------------------------------------------------------
        # 7. UROLOGICAL & METABOLIC
        # -------------------------------------------------------------
        self._mark(structured, text, "dysuria", (
            "burning while urinating", "burning urination", "burn when i urinate", "painful urination", "hurts to pee", "burning sensation when i pee",
            "burning when i pee", "burning while peeing", "burning when peeing", "burning pee", "pain when passing urine", "pain while urinating", "burning sensation when urinating",
            "urine burns", "pee burns", "stinging urination", "pain when peeing", "burning when passing urine", "burning during urination", "burns while urinating"
        ))
        self._mark(structured, text, "urinary_frequency", (
            "urinate frequently", "frequent urination", "peeing frequently", "frequent urge to pee", "urge to pee", "frequent urge",
            "wake up several times to urinate", "waking up several times at night to urinate", "waking up several times to urinate",
            "waking up at night to urinate", "urinate at night", "peeing at night", "frequent trips to the bathroom",
            "urinating at night", "urinating frequently", "passing urine frequently", "nocturia"
        ))
        self._mark(structured, text, "excessive_thirst", (
            "excessive thirst", "increased thirst", "very thirsty", "drinking a lot of water", "drinking much more water", "drink water frequently", "constantly thirsty",
            "unquenchable thirst", "always thirsty", "polydipsia", "thirsty"
        ))

        # -------------------------------------------------------------
        # 8. DERMATOLOGICAL & ALLERGY
        # -------------------------------------------------------------
        self._mark(structured, text, "rash", ("rash", "skin rash", "spots", "red spots", "hives", "urticaria", "welts", "petechiae", "pimples", "acne", "small bumps on skin"))
        self._mark(structured, text, "skin_itching", ("itch", "itching", "itchy skin", "itching after eating", "itching after using a new product", "skin feels irritated"))
        self._mark(structured, text, "bleeding", ("bleeding", "blood", "hemorrhage", "petechiae", "gum bleeding", "gums bleed", "nose bleed", "bloody"))

        # 8b. Thermal Burns & Scalds
        burn_kws = [
            "burnt", "burned", "burn injury", "burnt my", "burned my", "burn on", "burns on",
            "playing with fire", "flame", "scald", "scalded", "boiling water", "hot oil",
            "hot pan", "hot stove", "hot iron", "fire", "தீக்காயம்", "जल गया", "हाथ जल गया"
        ]
        is_thermal_burn = any(kw in text for kw in burn_kws) and not any(w in text for w in ("heartburn", "burning while", "burning urination", "burn when i pee", "stomach burning"))
        if is_thermal_burn:
            structured["burn_injury"] = True
            structured["thermal_burn"] = True
            if "burn_injury" not in structured["positive_symptoms"]:
                structured["positive_symptoms"].append("burn_injury")
            if "thermal_burn" not in structured["positive_symptoms"]:
                structured["positive_symptoms"].append("thermal_burn")

        if any(w in text for w in ("scald", "scalded", "boiling water", "hot liquid", "hot tea", "hot coffee")):
            structured["scald"] = True

        self._mark(structured, text, "blister", ("blister", "blisters", "fluid filled blister", "water blister"))

        # -------------------------------------------------------------
        # 9. SLEEP & PSYCHOLOGICAL
        # -------------------------------------------------------------
        self._mark(structured, text, "insomnia", ("cannot sleep", "difficulty sleeping", "cannot fall asleep", "wake up frequently", "insomnia", "waking up tired", "wake up tired", "trouble sleeping", "weak after waking up", "feel weak after waking up", "waking up weak", "sleepy all day", "feel sleepy all day", "feel sleepy"))
        self._mark(structured, text, "anxiety", ("anxiety", "stressed", "restless", "unusually restless", "trouble concentrating", "mentally tired", "nervous", "irritable"))

        # -------------------------------------------------------------
        # 10. EENT (EYE, EAR, NOSE, THROAT)
        # -------------------------------------------------------------
        self._mark(structured, text, "dry_eyes", ("dry eyes", "eyes feel dry", "eyes burn", "eyes are watery", "eyes water", "eyes itch", "blurred vision", "eyes are red"))
        self._mark(structured, text, "eye_redness", ("red eye", "red eyes", "red watery eye", "eye redness", "bloodshot eyes", "pink eye"))
        self._mark(structured, text, "eye_discharge", ("eye discharge", "discharge from eye", "morning crusting", "crusty eyes", "crusting and discharge"))
        self._mark(structured, text, "itchy_eyes", ("itchy eye", "itchy eyes", "eye itching"))
        self._mark(structured, text, "ear_pain", ("ear pain", "ear feels full", "ear feels blocked", "mild ear pain", "throbbing ear pain", "pain in my ear", "pain in ear"))
        self._mark(structured, text, "reduced_hearing", ("reduced hearing", "cannot hear well", "muffled hearing", "loss of hearing in ear", "hearing loss"))
        self._mark(structured, text, "swollen_tonsils", ("swollen tonsils", "red tonsils", "swollen red tonsils", "tonsils are swollen", "white patches on tonsils", "tonsils enlarged"))
        self._mark(structured, text, "painful_swallowing", ("painful swallowing", "hurts to swallow", "pain when swallowing", "pain on swallowing", "odynophagia"))
        self._mark(structured, text, "tinnitus", ("ringing in ear", "hear ringing", "ringing sometimes", "tinnitus"))
        self._mark(structured, text, "mouth_ulcers", ("mouth ulcer", "sore inside mouth", "gums hurt", "tooth hurts", "tooth sensitivity", "dry lips", "lips are cracking"))

        # -------------------------------------------------------------
        # 11. QUANTITATIVE HOME MEASUREMENTS PARSER
        # -------------------------------------------------------------
        # Temperature C / F
        temp_c_match = re.search(r"(\d{2}(?:\.\d+)?)\s*(?:°\s*c|celsius|c\b)", text)
        if temp_c_match:
            val = float(temp_c_match.group(1))
            if 35.0 <= val <= 43.0:
                structured["home_measurements"]["temperature_c"] = val
                structured["home_measurements"]["measurement_source"] = "home_measurement"
                if val >= 37.5:
                    structured["fever"] = True
                    if "fever" not in structured["positive_symptoms"]:
                        structured["positive_symptoms"].append("fever")

        temp_f_match = re.search(r"(\d{2,3}(?:\.\d+)?)\s*(?:°\s*f|fahrenheit|f\b|temp\b|temperature\b)", text) or re.search(r"(?:temp|temperature)\s*(?:of|is|around)?\s*(\d{2,3}(?:\.\d+)?)", text)
        if temp_f_match:
            val = float(temp_f_match.group(1))
            if 95.0 <= val <= 108.0:
                structured["home_measurements"]["temperature_f"] = val
                structured["home_measurements"]["measurement_source"] = "home_measurement"
                if val >= 99.5:
                    structured["fever"] = True
                    if "fever" not in structured["positive_symptoms"]:
                        structured["positive_symptoms"].append("fever")

        # Blood Pressure (e.g. "BP 140/90", "blood pressure is 140/90", "140 over 90", "140/90")
        bp_match = re.search(r"(?:(?:my\s+)?(?:bp|blood pressure|reading)\s*(?:is|=|was|of|around)?\s*|(?:\b))(\d{2,3})\s*(?:/|over)\s*(\d{2,3})(?:\s*mmhg)?", text)
        if bp_match:
            sys_val = int(bp_match.group(1))
            dia_val = int(bp_match.group(2))
            if 60 <= sys_val <= 260 and 40 <= dia_val <= 160:
                structured["home_measurements"]["bp_systolic"] = sys_val
                structured["home_measurements"]["bp_diastolic"] = dia_val
                structured["home_measurements"]["measurement_source"] = "home_measurement"
                structured["home_measurements"]["is_repeated_reading"] = "multiple times" in text or "repeated" in text or "every day" in text
                if sys_val >= 180 or dia_val >= 120:
                    structured["home_measurements"]["bp_category"] = "Hypertensive Crisis / Urgent Evaluation"
                elif sys_val >= 140 or dia_val >= 90:
                    structured["home_measurements"]["bp_category"] = "Stage 2 Elevated Blood Pressure"
                elif sys_val >= 130 or dia_val >= 80:
                    structured["home_measurements"]["bp_category"] = "Stage 1 Elevated Blood Pressure"
                else:
                    structured["home_measurements"]["bp_category"] = "Normal Blood Pressure"
        elif "blood pressure is high" in text or "high blood pressure" in text:
            structured["home_measurements"]["bp_status"] = "high"
        elif "blood pressure is low" in text or "low blood pressure" in text:
            structured["home_measurements"]["bp_status"] = "low"

        # Oxygen Saturation SpO2
        spo2_match = re.search(r"(?:oxygen|spo2|oxygen level)\s*(?:is\s*)?(\d{2,3})\s*%", text)
        if spo2_match:
            spo2_val = int(spo2_match.group(1))
            if 60 <= spo2_val <= 100:
                structured["home_measurements"]["spo2_percent"] = spo2_val
                structured["home_measurements"]["measurement_source"] = "home_measurement"

        # Pulse / Heart Rate
        pulse_match = re.search(r"(?:pulse|heart rate)\s*(?:is\s*)?(?:around\s*)?(\d{2,3})", text)
        if pulse_match:
            pulse_val = int(pulse_match.group(1))
            if 40 <= pulse_val <= 220:
                structured["home_measurements"]["pulse_bpm"] = pulse_val
                structured["home_measurements"]["measurement_source"] = "home_measurement"

        # Blood Glucose
        sugar_match = re.search(r"(?:blood sugar|glucose)\s*(?:is\s*)?(\d{2,3})", text)
        if sugar_match:
            structured["home_measurements"]["glucose_mg_dl"] = int(sugar_match.group(1))
            structured["home_measurements"]["measurement_source"] = "home_measurement"
        elif "blood sugar is high" in text or "high blood sugar" in text:
            structured["home_measurements"]["glucose_status"] = "high"
        elif "blood sugar is low" in text or "low blood sugar" in text:
            structured["home_measurements"]["glucose_status"] = "low"

        # Weight changes
        if "lost weight" in text or "losing weight" in text:
            structured["home_measurements"]["weight_trend"] = "loss"
        elif "gained weight" in text or "gaining weight" in text:
            structured["home_measurements"]["weight_trend"] = "gain"

        # -------------------------------------------------------------
        # 12. DURATION & TIMING
        # -------------------------------------------------------------
        dur_days_match = re.search(r"(\d+)\s*(?:day|days)", text)
        dur_weeks_match = re.search(r"(\d+)\s*(?:week|weeks)", text)
        if dur_days_match:
            structured["duration_days"] = int(dur_days_match.group(1))
        elif dur_weeks_match:
            structured["duration_days"] = int(dur_weeks_match.group(1)) * 7
        elif "since morning" in text or "this morning" in text or "since today" in text:
            structured["duration_days"] = 1
            structured["duration_text"] = "acute (< 24 hours)"
        elif "since yesterday" in text or "last night" in text:
            structured["duration_days"] = 1
            structured["duration_text"] = "1 day"
        elif "two days" in text or "couple of days" in text:
            structured["duration_days"] = 2
        elif "three days" in text:
            structured["duration_days"] = 3
        elif "one week" in text:
            structured["duration_days"] = 7
        elif "several weeks" in text or "months" in text or "chronic" in text:
            structured["duration_days"] = 21
            structured["duration_text"] = "chronic (> 2 weeks)"

        # Timing & Exertional Triggers
        triggers = [
            ("this morning", "morning"),
            ("since morning", "morning"),
            ("in the morning", "morning"),
            ("at night", "night"),
            ("after eating", "postprandial"),
            ("after meals", "postprandial"),
            ("spicy", "spicy_food"),
            ("after walking", "exertional_walking"),
            ("when walking", "exertional_walking"),
            ("while walking", "exertional_walking"),
            ("when i walk", "exertional_walking"),
            ("after standing", "exertional_standing"),
            ("after exercise", "post_exercise"),
            ("when lying down", "positional_supine"),
            ("when standing", "orthostatic_standing"),
            ("climbing stairs", "exertional_stairs"),
            ("when exposed to dust", "environmental_dust"),
            ("cold air", "cold_exposure")
        ]
        for phrase, label in triggers:
            if phrase in text and label not in structured["timing_triggers"]:
                structured["timing_triggers"].append(label)

        # Anatomical Locations
        locations = [
            ("leg", "lower_extremity"),
            ("legs", "lower_extremity"),
            ("calf", "calf"),
            ("feet", "feet"),
            ("foot", "foot"),
            ("ankle", "ankle"),
            ("knee", "knee"),
            ("back", "back"),
            ("lower back", "lower_back"),
            ("neck", "neck"),
            ("shoulder", "shoulder"),
            ("throat", "throat"),
            ("chest", "chest"),
            ("stomach", "epigastrium"),
            ("abdomen", "abdomen"),
            ("temple", "temple"),
            ("forehead", "forehead"),
            ("eye", "eye"),
            ("eyes", "eye"),
            ("ear", "ear"),
        ]
        for term, loc in locations:
            if term in text and loc not in structured["anatomical_locations"]:
                structured["anatomical_locations"].append(loc)

        # -------------------------------------------------------------
        # 14. COMPREHENSIVE MEDICAL PAIN SENSATION & ANATOMICAL ANALYZER
        # -------------------------------------------------------------
        pain_sensations = []
        if any(w in text for w in ("dull", "aching", "persistent ache", "soreness", "heavy ache", "constant ache", "bruised feeling")):
            pain_sensations.append("dull_aching")
        if any(w in text for w in ("sharp", "stabbing", "piercing", "cutting", "needle-like", "knife-like")):
            pain_sensations.append("sharp_stabbing")
        if any(w in text for w in ("burning sensation", "burning pain", "acid burn", "hot prickling")) or (any(w in text for w in ("burning", "burns")) and not structured.get("burn_injury")):
            pain_sensations.append("burning")
        if any(w in text for w in ("throbbing", "pulsing", "pounding", "heartbeat rhythm", "pulsating")):
            pain_sensations.append("throbbing")
        if any(w in text for w in ("cramping", "cramps", "tightening", "spasm", "colicky", "squeezing", "spasmodic")):
            pain_sensations.append("cramping")
        if any(w in text for w in ("shooting", "radiating", "travels down", "shocks down", "travels along")):
            pain_sensations.append("shooting")
        if any(w in text for w in ("tingling", "pins and needles", "prickling", "numbness", "numb", "paresthesia")):
            pain_sensations.append("tingling_numbness")
        if any(w in text for w in ("electric shock", "jolt", "shock-like", "zaps", "lightning bolt")):
            pain_sensations.append("electric_shock")
        if any(w in text for w in ("pressure", "tightness", "heavy weight", "band around", "vice-like", "compression")):
            pain_sensations.append("pressure_tightness")
        structured["pain_sensations"] = pain_sensations

        # Specific Anatomical Pain Conditions
        self._mark(structured, text, "toothache", ("tooth", "teeth", "toothache", "gums", "dental pain", "molar", "incisor", "cavity pain", "tooth hurts"))
        self._mark(structured, text, "jaw_pain", ("jaw", "tmj", "jaw clicking", "jaw pain", "mandible", "chewing pain", "jaw is sore", "jaw hurts"))
        self._mark(structured, text, "facial_pain", ("facial pain", "face pain", "cheek pain", "cheeks hurt", "trigeminal", "face is hurting"))
        self._mark(structured, text, "shoulder_pain", ("shoulder", "shoulders", "shoulder blade", "scapula", "rotator cuff", "shoulder hurts", "shoulder ache"))
        self._mark(structured, text, "elbow_pain", ("elbow", "elbows", "tennis elbow", "golf elbow", "golfer's elbow", "inner elbow", "outer elbow", "elbow hurts"))
        self._mark(structured, text, "wrist_pain", ("wrist", "wrists", "carpal tunnel", "thumb pain", "de quervain", "wrist sprain", "wrist hurts"))
        self._mark(structured, text, "hip_pain", ("hip", "hips", "groin", "trochanter", "lateral hip", "hip pain", "hip hurts", "outer hip"))
        self._mark(structured, text, "buttock_pain", ("buttock", "buttocks", "gluteal", "piriformis", "pain sitting on buttock"))
        self._mark(structured, text, "flank_pain", ("flank", "flank pain", "side pain", "kidney pain", "renal colic", "side of lower back"))
        self._mark(structured, text, "tailbone_pain", ("tailbone", "coccyx", "coccydynia", "tail bone", "pain sitting on tailbone"))
        self._mark(structured, text, "shin_pain", ("shin", "shins", "shin splints", "tibia", "tibial", "pain along shin", "shin pain"))
        self._mark(structured, text, "calf_pain", ("calf", "calves", "gastrocnemius", "calf cramp", "calf cramps", "charlie horse", "cramp in calf"))
        self._mark(structured, text, "heel_pain", ("heel", "heels", "achilles", "heel pain", "pain behind ankle", "bottom of heel"))
        self._mark(structured, text, "foot_pain", ("foot", "feet", "sole", "plantar", "toes", "big toe", "metatarsal", "foot hurts"))
        self._mark(structured, text, "menstrual_cramps", ("period", "menstrual", "menses", "dysmenorrhea", "cramps with period", "menstrual period", "period pain"))
        self._mark(structured, text, "widespread_pain", ("all over body", "whole body hurts", "pain everywhere", "widespread pain", "fibromyalgia", "all my joints and muscles"))

        # Map to 12 Anatomical Categories
        pain_locations = []
        pain_sub_sites = []
        if any(w in text for w in ("head", "forehead", "temple", "eye", "eyes", "sinus", "ear", "ears", "jaw", "tooth", "teeth", "cheek", "face")):
            pain_locations.append("head_face")
            for sub in ("whole head", "forehead", "temple", "behind eye", "eye", "sinus", "ear", "jaw", "tooth", "teeth", "cheek", "face"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("neck", "cervical", "throat", "pharynx", "tonsil")):
            pain_locations.append("neck_throat")
            for sub in ("front of neck", "back of neck", "cervical spine", "throat", "tonsils"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("shoulder", "shoulders", "shoulder blade", "scapula", "upper back")):
            pain_locations.append("shoulders_upper_back")
            for sub in ("right shoulder", "left shoulder", "shoulder blade", "scapula", "upper back"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("chest", "sternum", "breastbone", "rib", "ribs")):
            pain_locations.append("chest_ribs")
            for sub in ("center of chest", "left chest", "right chest", "ribs", "sternum"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("abdomen", "stomach", "belly", "epigastric", "navel", "flank")):
            pain_locations.append("abdomen")
            for sub in ("upper abdomen", "lower abdomen", "periumbilical", "epigastric", "flank"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("back", "lower back", "lumbar", "spine", "tailbone", "coccyx")):
            pain_locations.append("back_spine")
            for sub in ("lower back", "lumbar spine", "middle back", "tailbone", "coccyx"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("hip", "hips", "groin", "pelvis", "pelvic", "buttock", "buttocks", "piriformis")):
            pain_locations.append("pelvis_hip")
            for sub in ("right hip", "left hip", "groin", "pelvic region", "buttocks", "piriformis"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("arm", "bicep", "tricep", "elbow", "forearm", "wrist", "hand", "palm", "finger", "thumb")):
            pain_locations.append("arm_hand")
            for sub in ("upper arm", "biceps", "triceps", "elbow", "forearm", "wrist", "hand", "thumb", "fingers"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("leg", "thigh", "quadricep", "hamstring", "knee", "knees", "shin", "shins", "calf", "ankle", "heel", "foot", "feet", "toe", "toes")):
            pain_locations.append("leg_foot")
            for sub in ("thigh", "hamstring", "quadriceps", "knee", "shin", "calf", "ankle", "heel", "achilles", "foot", "toes"):
                if sub in text and sub not in pain_sub_sites:
                    pain_sub_sites.append(sub)
        if any(w in text for w in ("whole body", "all over", "everywhere", "widespread", "multiple joints", "all joints")):
            pain_locations.append("general_widespread")
            pain_sub_sites.append("widespread body")
        structured["pain_locations"] = pain_locations
        structured["pain_sub_sites"] = pain_sub_sites

        # Mechanism Classification
        has_thermal_injury = structured.get("burn_injury") or any(w in text for w in ("fire", "flame", "burnt", "burned", "scald", "boiling water", "hot oil", "hot pan"))
        is_neuropathic = (
            (
                any(s in pain_sensations for s in ("electric_shock", "tingling_numbness", "shooting"))
                or ("burning" in pain_sensations and any(loc in pain_locations for loc in ("arm_hand", "leg_foot", "head_face")))
            ) and not has_thermal_injury
        ) or any(w in text for w in ("neuropathy", "nerve pain", "pinched nerve", "sciatica", "radiculopathy", "carpal tunnel"))
        is_visceral = (
            any(s in pain_sensations for s in ("cramping",))
            or any(loc in pain_locations for loc in ("abdomen", "pelvis_hip"))
            or any(w in text for w in ("stomach", "abdominal", "period", "colic", "bowel", "menstrual"))
        ) and not any(w in text for w in ("muscle cramp", "calf cramp"))
        is_nociplastic = (
            "general_widespread" in pain_locations
            or "fibromyalgia" in text
            or (structured.get("body_pain") and structured.get("fatigue") and structured.get("duration_days", 0) >= 21)
        )

        if is_nociplastic:
            structured["pain_mechanism"] = "nociplastic"
        elif is_neuropathic:
            structured["pain_mechanism"] = "neuropathic"
            structured["neuropathic_pain"] = True
        elif is_visceral:
            structured["pain_mechanism"] = "nociceptive_visceral"
        else:
            structured["pain_mechanism"] = "nociceptive_somatic"

        # Chronicity Classification
        is_chronic = (
            (structured.get("duration_days") is not None and structured["duration_days"] >= 14)
            or any(w in text for w in ("chronic", "months", "years", "constant for weeks", "for a long time", "several months", "past year"))
        )
        structured["pain_chronicity"] = "chronic" if is_chronic else "acute"

        # Severity / Intensity Extraction
        if any(w in text for w in (
            "severe", "unbearable", "excruciating", "violent", "crushing",
            "extreme", "debilitating", "intense", "worst", "very bad", "acute severe",
            "கடுமையான", "तीव्र", "बहुत तेज"
        )):
            structured["severity"] = "severe"
        elif any(w in text for w in (
            "moderate", "worsening", "persistent", "increasing", "troublesome", "medium",
            "மிதமான", "मध्यम"
        )):
            structured["severity"] = "moderate"
        elif any(w in text for w in (
            "mild", "slight", "minor", "a bit", "light",
            "லேசான", "हल्का"
        )):
            structured["severity"] = "mild"

        return structured