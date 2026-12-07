"""
IntakeAgent — Interactive Clinical Intake & Adaptive Questioning System.

Manages conversational diagnostic intake:
1. Analyzes initial chief complaint across all 50 clinical disease domains.
2. Prompts for missing demographic/vital information.
3. Dynamically selects discriminating clinical questions based on suspected diseases.
4. Adapts subsequent questions based on previous answers.
5. Translates patient answers into canonical clinical findings and structured symptom flags.
6. Screens for emergency red flags (cardiac radiation, thunderclap headache, GI bleeding, anaphylaxis, severe dengue hemorrhagic signs).
7. Aggregates all patient answers into the final multi-agent clinical diagnosis pipeline.
"""

import uuid
from typing import Optional, Dict, Any, List
from agents.clinical_reference import (
    classify_age_group,
    detect_red_flags
)
from agents.red_flag_engine import RedFlagEngine

# Comprehensive diagnostic question banks per clinical domain
DIAGNOSTIC_DISCRIMINATORS = {
    "ChestPain": [
        {
            "id": "chest_nature",
            "text": "What does the chest discomfort feel like?",
            "type": "choice",
            "options": [
                "Sharp pain when pressing on ribs / sternum (tender to touch)",
                "Heavy pressure, squeezing, or crushing tightness in center of chest",
                "Burning sensation behind breastbone (acid reflux)",
                "Dull muscular ache across chest and body"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Costochondritis", "Musculoskeletal Chest Pain", "Acid Reflux", "Angina"]
        },
        {
            "id": "chest_radiation_redflag",
            "text": "Does the pain radiate to your left arm, jaw, neck, or back, or do you have sweating / dizziness?",
            "type": "boolean",
            "options": ["Yes (Emergency sign)", "No"],
            "importance": "critical",
            "category": "red_flag"
        },
        {
            "id": "chest_duration",
            "text": "How long has this chest discomfort been present?",
            "type": "choice",
            "options": ["Started in the last few hours", "1–3 days", "Over a week", "Intermittent with posture/movement"],
            "importance": "recommended",
            "category": "duration"
        },
        {
            "id": "chest_cough_fever",
            "text": "Do you have any accompanying cough, high fever, or colored phlegm?",
            "type": "boolean",
            "options": ["Yes", "No"],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Pneumonia", "Bronchitis", "Costochondritis"]
        }
    ],
    "Respiratory": [
        {
            "id": "resp_duration",
            "text": "How many days have you had the cough or respiratory symptoms?",
            "type": "choice",
            "options": ["1–3 days (acute)", "4–7 days", "1–3 weeks", "More than 3 weeks"],
            "importance": "critical",
            "category": "duration"
        },
        {
            "id": "resp_cough_nature",
            "text": "What does your cough feel like and is it producing phlegm?",
            "type": "choice",
            "options": [
                "Dry irritating cough (no phlegm)",
                "Clear watery mucus with runny nose",
                "Thick yellow or green phlegm",
                "No cough, mainly sore throat and sneezing"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Common Cold", "Bronchitis", "Pneumonia", "Tonsillitis"]
        },
        {
            "id": "resp_fever_chills",
            "text": "Do you have a fever, chills, or generalized body aches?",
            "type": "choice",
            "options": ["No fever", "Mild low-grade fever (<100°F)", "High fever (>101°F) with shivering"],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Common Cold", "Influenza", "Viral Fever"]
        },
        {
            "id": "resp_breath_difficulty",
            "text": "Are you experiencing shortness of breath or wheezing even while resting?",
            "type": "boolean",
            "options": ["Yes", "No"],
            "importance": "critical",
            "category": "red_flag"
        },
        {
            "id": "resp_throat_swallowing",
            "text": "Is swallowing very painful, or do you have a runny/blocked nose with sneezing?",
            "type": "choice",
            "options": ["Painful swallowing / sore throat", "Runny nose and sneezing", "Both", "Neither"],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Tonsillitis", "Common Cold", "Sinusitis"]
        }
    ],
    "Headache": [
        {
            "id": "headache_location",
            "text": "Where is the headache located and what is its character?",
            "type": "choice",
            "options": [
                "One-sided throbbing / pulsating pain",
                "Tight band squeezing around both sides of forehead",
                "Behind eyes, forehead, and cheekbones (facial pressure)",
                "Sharp piercing pain around one eye with tearing"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Migraine", "Tension Headache", "Sinus Headache", "Cluster Headache"]
        },
        {
            "id": "headache_nausea_aura",
            "text": "Are you sensitive to bright lights/sounds, or experiencing nausea with the headache?",
            "type": "boolean",
            "options": ["Yes (with nausea / light sensitivity)", "No"],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Migraine", "Tension Headache"]
        },
        {
            "id": "headache_dizziness_type",
            "text": "Do you feel like the room is spinning when you turn your head (vertigo), or a lightheaded feeling?",
            "type": "choice",
            "options": ["Spinning sensation (Vertigo)", "Lightheadedness / faint feeling", "No dizziness"],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Vertigo", "Tension Headache", "Anxiety"]
        },
        {
            "id": "headache_thunderclap_redflag",
            "text": "Did this headache strike suddenly at maximum severity in seconds ('worst headache of life'), or is there weakness/speech trouble?",
            "type": "boolean",
            "options": ["Yes (Emergency sign)", "No"],
            "importance": "critical",
            "category": "red_flag"
        }
    ],
    "Abdominal": [
        {
            "id": "abd_location",
            "text": "Where is the abdominal discomfort located?",
            "type": "choice",
            "options": [
                "Upper middle stomach (burning / acidity)",
                "Lower abdomen / generalized cramping",
                "Right lower side (sharp pain)",
                "All over with gas and bloating"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Acid Reflux", "Gastritis", "Gastroenteritis", "Irritable Bowel Syndrome"]
        },
        {
            "id": "abd_bowel_vomit",
            "text": "Are you experiencing diarrhea, vomiting, or constipation?",
            "type": "choice",
            "options": [
                "Frequent watery loose stools",
                "Nausea and vomiting only",
                "Both vomiting and diarrhea",
                "Difficulty passing hard stools (constipation)",
                "No diarrhea or vomiting"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Gastroenteritis", "Gastritis", "Constipation", "Acid Reflux"]
        },
        {
            "id": "abd_duration",
            "text": "How long have these digestive symptoms been present?",
            "type": "choice",
            "options": ["Started today / < 24 hours", "1–3 days", "4–7 days", "Chronic (> 2 weeks)"],
            "importance": "recommended",
            "category": "duration"
        },
        {
            "id": "abd_blood_redflag",
            "text": "Have you seen any blood in your vomit or black/tarry or bloody stools?",
            "type": "boolean",
            "options": ["Yes (Emergency sign)", "No"],
            "importance": "critical",
            "category": "red_flag"
        },
        {
            "id": "abd_meal_relation",
            "text": "Is the burning/pain worse after eating or lying down, or relieved by antacids?",
            "type": "choice",
            "options": [
                "Worse after meals / lying down (acid burning)",
                "Relieved after eating or antacids",
                "No relation to food"
            ],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Acid Reflux", "Gastritis"]
        }
    ],
    "Musculoskeletal": [
        {
            "id": "msk_onset",
            "text": "Did the pain start suddenly after an injury, fall, workout, or heavy lifting?",
            "type": "choice",
            "options": [
                "Sudden strain after lifting / workout",
                "Direct fall / twisted joint",
                "Gradual stiffness / long-term ache"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Muscle Strain", "Ankle Sprain", "Osteoarthritis"]
        },
        {
            "id": "msk_weight_mobility",
            "text": "Are you able to move the joint and walk normally?",
            "type": "choice",
            "options": [
                "Yes, able to walk and move",
                "Limited movement due to pain",
                "Cannot bear weight or move joint at all"
            ],
            "importance": "critical",
            "category": "red_flag"
        },
        {
            "id": "msk_swelling_nerve",
            "text": "Is there visible swelling, or shooting numbness/tingling down your leg or arm?",
            "type": "choice",
            "options": [
                "Visible swelling and warmth",
                "Shooting tingling / numbness (nerve pain)",
                "No swelling or tingling, just muscle ache"
            ],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Sciatica", "Lower Back Pain", "Ankle Sprain", "Carpal Tunnel Syndrome"]
        },
        {
            "id": "msk_duration",
            "text": "How many days has this pain persisted?",
            "type": "choice",
            "options": ["1–3 days (acute)", "4–14 days", "More than 4 weeks (chronic)"],
            "importance": "recommended",
            "category": "duration"
        }
    ],
    "Urological": [
        {
            "id": "uri_burning",
            "text": "Do you feel a sharp burning or stinging sensation while passing urine?",
            "type": "boolean",
            "options": ["Yes", "No"],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["UTI"]
        },
        {
            "id": "uri_frequency_fever",
            "text": "Do you have an urgent need to urinate frequently, or fever with back/flank pain?",
            "type": "choice",
            "options": [
                "Frequent urgent urination",
                "High fever with lower back/kidney pain (pyelonephritis risk)",
                "Just mild burning, no frequency",
                "No"
            ],
            "importance": "critical",
            "category": "red_flag"
        },
        {
            "id": "uri_blood_odor",
            "text": "Have you noticed any blood in the urine, cloudiness, or strong foul odor?",
            "type": "boolean",
            "options": ["Yes", "No"],
            "importance": "recommended",
            "category": "discriminating"
        }
    ],
    "Dermatological": [
        {
            "id": "skin_appearance",
            "text": "What does the rash or skin symptom look like?",
            "type": "choice",
            "options": [
                "Raised red itchy welts / hives (allergy)",
                "Dry, red, flaking or peeling patches",
                "Tiny red spots / petechiae",
                "Blisters or pus-filled bumps"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Skin Allergy", "Dengue Fever"]
        },
        {
            "id": "skin_itch_trigger",
            "text": "Is there intense itching, or was there exposure to a new soap, food, insect, or medication?",
            "type": "choice",
            "options": [
                "Yes, severe itching / new allergen exposure",
                "Mild itching",
                "No itching, mostly painful / tender"
            ],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Skin Allergy"]
        },
        {
            "id": "skin_anaphylaxis_redflag",
            "text": "Are you experiencing any swelling of the lips, tongue, throat, or difficulty breathing?",
            "type": "boolean",
            "options": ["Yes (Immediate emergency)", "No"],
            "importance": "critical",
            "category": "red_flag"
        }
    ],
    "EENT": [
        {
            "id": "eent_symptoms",
            "text": "For ear or eye symptoms, what are you experiencing?",
            "type": "choice",
            "options": [
                "Eye redness with watery discharge & itching (Conjunctivitis)",
                "Thick yellow/green eye or ear discharge",
                "Ear canal pain / blocked hearing (Ear Infection)",
                "Throat redness and painful swallowing (Tonsillitis)"
            ],
            "importance": "critical",
            "category": "discriminating",
            "discriminates": ["Conjunctivitis", "Ear Infection", "Tonsillitis"]
        },
        {
            "id": "eent_sinus_swollen",
            "text": "Do you have facial pressure over your cheekbones/forehead or swollen neck glands?",
            "type": "choice",
            "options": [
                "Facial sinus pressure and blocked nose (Sinusitis)",
                "Swollen tender neck glands with fever",
                "Neither"
            ],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Sinusitis", "Tonsillitis"]
        }
    ],
    "Fever": [
        {
            "id": "fever_severity",
            "text": "How high is the fever and how many days have you had it?",
            "type": "choice",
            "options": [
                "1–3 days with mild fever (<101°F)",
                "1–3 days with high fever (>102°F)",
                "4–7 days continuous fever",
                "More than 1 week"
            ],
            "importance": "critical",
            "category": "duration"
        },
        {
            "id": "fever_dengue_signs",
            "text": "Have you noticed any red spots on your skin, bleeding gums/nose, or severe pain behind the eyes?",
            "type": "boolean",
            "options": ["Yes (Dengue warning sign)", "No"],
            "importance": "critical",
            "category": "red_flag",
            "discriminates": ["Dengue Fever", "Viral Fever"]
        },
        {
            "id": "fever_malaria_pattern",
            "text": "Do you experience periodic severe shivering chills followed by high fever and intense sweating?",
            "type": "boolean",
            "options": ["Yes (Malaria pattern)", "No"],
            "importance": "recommended",
            "category": "discriminating",
            "discriminates": ["Malaria", "Typhoid Fever", "Bacterial Fever"]
        },
        {
            "id": "fever_associated",
            "text": "Do you have accompanying cough, stomach pain, or burning urination?",
            "type": "choice",
            "options": [
                "Cough and runny nose (viral/respiratory)",
                "Stomach pain and loose stools (enteric/typhoid)",
                "Burning urination (urinary infection)",
                "No other symptoms, just fever and body ache"
            ],
            "importance": "recommended",
            "category": "discriminating"
        }
    ],
    "General": [
        {
            "id": "gen_onset_nature",
            "text": "How did these symptoms begin and where are they most severe?",
            "type": "choice",
            "options": [
                "Gradually worsening over several days",
                "Suddenly within the last 24 hours",
                "Intermittent / comes and goes with activities",
                "Constant generalized discomfort"
            ],
            "importance": "critical",
            "category": "discriminating"
        },
        {
            "id": "gen_severity",
            "text": "How severe is your discomfort overall?",
            "type": "choice",
            "options": [
                "Mild — noticeable but does not stop daily tasks",
                "Moderate — interferes with some normal activities",
                "Severe — cannot perform daily activities"
            ],
            "importance": "critical",
            "category": "severity"
        },
        {
            "id": "gen_fever_chills",
            "text": "Do you have any measured fever, chills, or night sweats?",
            "type": "boolean",
            "options": ["Yes", "No"],
            "importance": "recommended",
            "category": "discriminating"
        }
    ]
}

# Explicit clinical finding translations from question answers
FINDINGS_MAP = {
    "fever_dengue_signs": {
        "yes": "rash with red petechial spots, bleeding gums or nose, severe retro-orbital eye pain behind eyes, intense joint and bone aches, suspected dengue fever",
        "no": ""
    },
    "fever_malaria_pattern": {
        "yes": "cyclical malaria paroxysmal fever chills rigors profuse sweating malaria parasite",
        "no": ""
    },
    "fever_severity": {
        "1–3 days with mild fever (<101°F)": "mild low-grade fever for 1 to 3 days",
        "1–3 days with high fever (>102°F)": "high fever for 1 to 3 days",
        "4–7 days continuous fever": "continuous prolonged fever for 4 to 7 days",
        "More than 1 week": "prolonged step-ladder fever for over a week"
    },
    "fever_associated": {
        "Cough and runny nose (viral/respiratory)": "cough, runny nose, and upper respiratory congestion",
        "Stomach pain and loose stools (enteric/typhoid)": "abdominal pain, gastrointestinal cramps, and loose stools",
        "Burning urination (urinary infection)": "sharp dysuria, burning urination, and pelvic discomfort",
        "No other symptoms, just fever and body ache": "isolated fever and body ache"
    },

    "chest_nature": {
        "Sharp pain when pressing on ribs / sternum (tender to touch)": "sharp localized chest wall pain, costochondral cartilage tenderness reproducible on palpation, pain worse with deep breaths, costochondritis",
        "Heavy pressure, squeezing, or crushing tightness in center of chest": "retrosternal crushing chest pressure, tightness, suspected angina or acute coronary syndrome",
        "Burning sensation behind breastbone (acid reflux)": "retrosternal burning sensation, acid reflux, heartburn after meals worse lying flat",
        "Dull muscular ache across chest and body": "dull diffuse musculoskeletal chest and body ache"
    },
    "chest_radiation_redflag": {
        "yes": "chest pain radiating to left arm, neck, jaw, diaphoresis sweating, dizziness, cardiac red flag",
        "no": ""
    },
    "chest_cough_fever": {
        "yes": "productive cough, high fever, chest pain on breathing",
        "no": ""
    },

    "resp_cough_nature": {
        "Dry irritating cough (no phlegm)": "dry non-productive irritating cough",
        "Clear watery mucus with runny nose": "clear rhinorrhea, runny nose, sneezing, mild cold",
        "Thick yellow or green phlegm": "productive cough with purulent yellow-green sputum, chest congestion, bronchitis",
        "No cough, mainly sore throat and sneezing": "severe sore throat, painful swallowing, sneezing"
    },
    "resp_breath_difficulty": {
        "yes": "severe shortness of breath, expiratory wheezing, dyspnea at rest, asthma exacerbation",
        "no": "no shortness of breath"
    },
    "resp_throat_swallowing": {
        "Painful swallowing / sore throat": "severe throat pain, painful swallowing, tonsillar redness with exudate, tonsillitis",
        "Runny nose and sneezing": "runny nose, frequent sneezing, nasal congestion, common cold",
        "Both": "sore throat, painful swallowing, runny nose, and sneezing",
        "Neither": "no sore throat or nasal discharge"
    },
    "headache_location": {
        "One-sided throbbing / pulsating pain": "severe unilateral throbbing pulsating headache, migraine presentation",
        "Tight band squeezing around both sides of forehead": "bilateral band-like squeezing pressure across forehead and scalp, tension headache",
        "Behind eyes, forehead, and cheekbones (facial pressure)": "facial sinus fullness and pressure over cheekbones and forehead, sinus headache, sinusitis",
        "Sharp piercing pain around one eye with tearing": "stabbing piercing periorbital eye pain with tearing and redness, cluster headache"
    },
    "headache_nausea_aura": {
        "yes": "photophobia light sensitivity, phonophobia sound sensitivity, nausea, visual aura, migraine",
        "no": "no nausea or photophobia"
    },
    "headache_dizziness_type": {
        "Spinning sensation (Vertigo)": "true rotational room-spinning sensation, vestibular vertigo, nausea with head movement",
        "Lightheadedness / faint feeling": "lightheadedness, presyncope, feeling faint",
        "No dizziness": "no dizziness or vertigo"
    },
    "uri_burning": {
        "yes": "dysuria, sharp burning stinging sensation during micturition, urinary frequency, UTI",
        "no": "no burning on urination"
    },
    "uri_frequency_fever": {
        "Frequent urgent urination": "urinary frequency, urinary urgency, constant bladder pressure",
        "High fever with lower back/kidney pain (pyelonephritis risk)": "high fever, severe flank kidney pain, backache, pyelonephritis risk",
        "Just mild burning, no frequency": "mild dysuria without frequency",
        "No": "normal urination frequency"
    },
    "uri_blood_odor": {
        "yes": "hematuria blood in urine, cloudy foul-smelling urine",
        "no": "clear normal urine"
    },
    "abd_bowel_vomit": {
        "Frequent watery loose stools": "frequent watery diarrhea, multiple loose motions, dehydration risk",
        "Nausea and vomiting only": "persistent nausea, repeated vomiting, stomach distress",
        "Both vomiting and diarrhea": "acute gastroenteritis, profuse vomiting and watery diarrhea",
        "Difficulty passing hard stools (constipation)": "chronic constipation, hard dry stools, painful straining",
        "No diarrhea or vomiting": "no diarrhea or vomiting"
    },
    "abd_location": {
        "Upper middle stomach (burning / acidity)": "epigastric burning pain, stomach acidity, dyspepsia, gastritis",
        "Lower abdomen / generalized cramping": "lower abdominal cramping spasms, bloating, IBS",
        "Right lower side (sharp pain)": "sharp localized right lower quadrant abdominal tenderness, appendicitis risk",
        "All over with gas and bloating": "generalized abdominal distension, gas, flatulence, bloating"
    },
    "msk_swelling_nerve": {
        "Shooting tingling / numbness (nerve pain)": "sharp electric shooting pain radiating down leg from lower back to foot, sciatica nerve pain",
        "Visible swelling and warmth": "joint swelling, localized warmth, inflammatory edema",
        "No swelling or tingling, just muscle ache": "localized muscular soreness without nerve radiation"
    },
    "msk_onset": {
        "Sudden strain after lifting / workout": "acute muscle strain following physical exertion or heavy lifting",
        "Direct fall / twisted joint": "joint inversion trauma, twisted ankle sprain, sudden sharp pain",
        "Gradual stiffness / long-term ache": "chronic joint stiffness worse after rest, crepitus, osteoarthritis"
    },
    "skin_appearance": {
        "Raised red itchy welts / hives (allergy)": "raised erythematous pruritic wheals, acute hives, urticaria skin allergy",
        "Dry, red, flaking or peeling patches": "dry scaling erythematous patches, dermatitis",
        "Tiny red spots / petechiae": "petechial red purpuric spots, bleeding tendencies under skin, dengue risk",
        "Blisters or pus-filled bumps": "follicular pustules, purulent skin lesions, bacterial infection"
    }
}


class IntakeAgent:
    """Manages conversational intake sessions with patients."""

    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.red_flag_engine = RedFlagEngine()

    def start_session(self, *args, **kwargs):
        return self.start_intake(*args, **kwargs)

    def start_intake(
        self,
        name: str = "Anonymous",
        symptoms: str = "",
        age: Optional[int] = None,
        gender: str = "unknown",
        allergies: str = "none",
        conditions: str = "none",
        **kwargs
    ) -> Dict[str, Any]:
        """Initialize a new clinical intake session."""
        session_id = str(uuid.uuid4())
        session = {
            "session_id": session_id,
            "patient": {
                "name": name,
                "symptoms": symptoms,
                "age": age,
                "gender": gender,
                "allergies": allergies,
                "conditions": conditions
            },
            "history": [],
            "answers": {},
            "asked_question_ids": set(),
            "status": "in_progress",  # in_progress | ready_for_diagnosis | emergency
            "rounds": 0,
            "max_rounds": 4
        }
        self.sessions[session_id] = session

        # Generate the first question
        next_q = self._get_next_question(session)

        return {
            "session_id": session_id,
            "status": session["status"],
            "question": next_q,
            "patient_summary": {
                "name": name,
                "age": age,
                "age_group": classify_age_group(age),
                "symptoms": symptoms
            }
        }

    def process_answer(
        self,
        session_id: str,
        question_id: str,
        answer: Any,
        updated_patient_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Record the patient's answer and return the next question or readiness."""
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found", "status": "expired"}

        if updated_patient_info:
            for k, v in updated_patient_info.items():
                if v is not None:
                    session["patient"][k] = v

        if question_id == "ask_age":
            try:
                session["patient"]["age"] = int(answer)
            except (ValueError, TypeError):
                pass

        # Record answer
        session["answers"][question_id] = answer
        session["asked_question_ids"].add(question_id)
        session["rounds"] += 1

        # Check for immediate emergency answer / red flags
        ans_str = str(answer).lower()
        rf_eval = self.red_flag_engine.evaluate(
            raw_text=f"{session['patient'].get('symptoms', '')} {ans_str}",
            intake_answers=session["answers"]
        )
        if rf_eval["red_flag_detected"] and rf_eval["severity"] in ("CRITICAL", "HIGH"):
            session["status"] = "emergency"
            return {
                "session_id": session_id,
                "status": "emergency",
                "emergency_alert": rf_eval["emergency_message"],
                "ready_for_diagnosis": True,
                "collected_data": self.get_collected_patient_data(session_id)
            }

        # Check if we should conclude questioning (3-4 rounds reached)
        next_q = self._get_next_question(session)
        if not next_q or session["rounds"] >= session["max_rounds"]:
            session["status"] = "ready_for_diagnosis"
            return {
                "session_id": session_id,
                "status": "ready_for_diagnosis",
                "ready_for_diagnosis": True,
                "question": None,
                "collected_data": self.get_collected_patient_data(session_id)
            }

        return {
            "session_id": session_id,
            "status": "in_progress",
            "ready_for_diagnosis": False,
            "question": next_q,
            "round": session["rounds"],
            "max_rounds": session["max_rounds"]
        }

    def _detect_domains(self, symptoms_text: str) -> List[str]:
        """Map symptom text to prioritized clinical domains."""
        st = symptoms_text.lower()
        domains = []

        # 1. Chest pain / Cardiac / Wall pain (Highest priority if chest mentioned)
        if any(w in st for w in ["chest pain", "chest tightness", "chest pressure", "rib pain", "breastbone", "sternum", "நெஞ்சு வலி", "छाती में दर्द"]):
            domains.append("ChestPain")

        # 2. Abdominal / Gastrointestinal / Bowel
        if any(w in st for w in ["stomach", "vomit", "diarrhea", "nausea", "abdomen", "loose stool", "acid", "reflux", "heartburn", "constipat", "bloat", "gas", "cramp", "stool", "bowel", "passage", "internal bleeding", "gut", "വയிறு வலி", "पेट दर्द"]):
            domains.append("Abdominal")

        # 3. Dermatological / Skin Allergy / Lesions
        if any(w in st for w in ["rash", "itch", "hives", "skin", "welts", "allergy", "eczema", "lesion", "scale", "dry scale", "patch", "scaling", "flaking", "peeling", "blister", "spots", "spot", "appearnce", "appearance", "plaque", "bump", "dermatitis", "அரிப்பு", "खुजली"]):
            domains.append("Dermatological")

        # 4. Headache / Neurological
        if any(w in st for w in ["headache", "head pain", "migraine", "dizzy", "dizziness", "vertigo", "spinning", "lightheaded", "தலைவலி", "தலைச்சுற்றல்", "सिरदर्द", "चक्कर"]):
            domains.append("Headache")

        # 5. Respiratory (Cough, Cold, Sore Throat, Sputum, Breathing)
        # Avoid matching "mucus" when it refers to "stools with excess mucous"
        has_resp_mucus = ("mucus" in st or "mucous" in st or "phlegm" in st or "sputum" in st) and not any(w in st for w in ["stool", "bowel", "constipat", "diarrhea", "motion", "cramp", "passage", "gut"])
        has_cold_illness = "cold" in st and not any(w in st for w in ["sensitive to cold", "sensitivity to cold", "intolerance to cold", "cold water", "cold drink", "cold drinks", "cold food", "cold breeze"])
        if any(w in st for w in ["cough", "runny nose", "sore throat", "breath", "wheez", "sneez", "congestion", "இருமல்", "சளி", "खांसी", "जुकाम"]) or has_resp_mucus or has_cold_illness:
            domains.append("Respiratory")

        # 6. Urological / Urinary
        if any(w in st for w in ["urin", "burning", "pee", "bladder", "kidney", "peeing", "மூत्र"]):
            domains.append("Urological")

        # 7. Musculoskeletal / Joint / Body Pain
        if any(w in st for w in ["body pain", "back pain", "knee", "joint", "shoulder", "neck", "ankle", "sprain", "muscle", "strain", "sciatica", "leg pain", "முதுகு வலி", "கால் வலி", "दर्द"]):
            domains.append("Musculoskeletal")

        # 8. EENT
        if any(w in st for w in ["ear pain", "ear ache", "eye red", "red eye", "conjunctiv", "tonsil", "sinus", "காது வலி", "கண்"]):
            domains.append("EENT")

        # 9. Fever & Systemic
        if any(w in st for w in ["fever", "temperature", "chills", "sweat", "hot", "shiver", "காய்ச்சல்", "बुखार"]):
            domains.append("Fever")

        return domains if domains else ["General"]

    def _get_next_question(self, session: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Intelligently pick the highest-priority unasked question based on patient's symptoms & previous answers."""
        patient = session["patient"]
        asked = session["asked_question_ids"]
        symptoms_text = str(patient.get("symptoms", "")).lower()
        age = patient.get("age")

        # 1. Ask for Age if missing
        if age is None and "ask_age" not in asked:
            return {
                "id": "ask_age",
                "text": "What is the patient's age in years?",
                "type": "numeric",
                "unit": "years",
                "placeholder": "e.g., 25",
                "importance": "critical",
                "category": "vital_info"
            }

        # 2. Match clinical domains from chief symptoms
        domains = self._detect_domains(symptoms_text)
        matched_domain_questions: List[Dict[str, Any]] = []

        for d in domains:
            matched_domain_questions.extend(DIAGNOSTIC_DISCRIMINATORS.get(d, []))

        # Filter out questions already asked
        candidate_qs = [q for q in matched_domain_questions if q["id"] not in asked]

        # Adaptive Filtering: if user already reported no cough/fever, don't ask about phlegm
        answers = session.get("answers", {})
        if "chest_cough_fever" in answers and str(answers["chest_cough_fever"]).lower() == "no":
            candidate_qs = [q for q in candidate_qs if q["id"] != "resp_cough_nature"]

        if candidate_qs:
            # Prioritize critical questions first
            candidate_qs.sort(key=lambda q: 0 if q.get("importance") == "critical" else 1)
            return candidate_qs[0]

        # 3. Dynamic Groq-Assisted Adaptive Question for comprehensive symptom coverage
        if session["rounds"] < session.get("max_rounds", 4):
            dynamic_q = self._generate_adaptive_groq_question(session)
            if dynamic_q:
                return dynamic_q

            if "general_duration" not in asked:
                return {
                    "id": "general_duration",
                    "text": "How many days have you been experiencing these symptoms?",
                    "type": "choice",
                    "options": ["Started today / < 24 hours", "1–3 days", "4–7 days", "More than a week"],
                    "importance": "recommended",
                    "category": "duration"
                }

        return None

    def _generate_adaptive_groq_question(self, session: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Uses Groq to generate a targeted clinical discriminating question tailored to this patient."""
        from services.llm_provider import llm_provider
        patient = session["patient"]
        symptoms = patient.get("symptoms", "")
        age = patient.get("age")
        gender = patient.get("gender")
        answers = session.get("answers", {})

        prompt = f"""You are an expert clinical physician conducting a diagnostic intake.
Patient Chief Complaint: "{symptoms}"
Age: {age if age is not None else 'Not provided'}, Gender: {gender}
Current Intake Answers: {answers}

Formulate exactly ONE essential, discriminating clinical follow-up question with 3-4 realistic choices to narrow down the differential diagnosis or check for acute warning signs.
Respond ONLY with strict JSON:
{{
  "id": "adaptive_q_{session['rounds'] + 1}",
  "text": "Clear concise question to the patient?",
  "type": "choice",
  "options": ["Specific finding A", "Specific finding B", "Specific finding C", "None of these"],
  "importance": "critical"
}}"""
        system_prompt = "You are a board-certified AI clinical triage physician. Output strict JSON only."
        try:
            res = llm_provider.generate_json(prompt, system_prompt)
            if res and res.get("text") and res.get("options") and isinstance(res.get("options"), list) and len(res.get("options")) >= 2:
                res["id"] = f"adaptive_q_{session['rounds'] + 1}"
                res["type"] = "choice"
                res["importance"] = res.get("importance", "critical")
                res["category"] = "discriminating"
                return res
        except Exception as e:
            pass
        return None

    def get_collected_patient_data(self, session_id: str) -> Dict[str, Any]:
        """Aggregate patient info and collected answers into an enriched profile for diagnosis."""
        session = self.sessions.get(session_id)
        if not session:
            return {}

        patient = session["patient"]
        answers = session["answers"]

        # Translate answers to rich canonical clinical symptom tokens
        findings_tokens: List[str] = []
        for qid, ans in answers.items():
            if qid == "ask_age":
                continue
            ans_str = str(ans).strip().lower()

            if qid in FINDINGS_MAP:
                q_map = FINDINGS_MAP[qid]
                # Check exact or boolean match
                if ans_str in ("yes", "true", "yes (dengue warning sign)", "yes (emergency sign)", "yes (with nausea / light sensitivity)", "yes (malaria pattern)", "yes (immediate emergency)"):
                    if "yes" in q_map:
                        findings_tokens.append(q_map["yes"])
                elif ans_str in ("no", "false"):
                    if "no" in q_map:
                        findings_tokens.append(q_map["no"])
                else:
                    # Match against choice options
                    matched = False
                    for opt_key, opt_desc in q_map.items():
                        if opt_key.lower() in ans_str or ans_str in opt_key.lower():
                            findings_tokens.append(opt_desc)
                            matched = True
                            break
                    if not matched and ans_str not in ("no", "none", "neither", "skipped by user"):
                        findings_tokens.append(f"{qid.replace('_', ' ')}: {ans}")
            else:
                if ans_str not in ("no", "false", "none", "neither", "skipped by user"):
                    findings_tokens.append(f"{qid.replace('_', ' ')}: {ans}")

        raw_symptom_str = str(patient.get("symptoms", "")).strip()
        enriched_symptoms = raw_symptom_str
        if findings_tokens:
            enriched_symptoms = f"{raw_symptom_str}. {', '.join(findings_tokens)}."

        return {
            "name": patient.get("name", "Anonymous"),
            "age": patient.get("age"),
            "gender": patient.get("gender", "unknown"),
            "allergies": patient.get("allergies", "none"),
            "conditions": patient.get("conditions", "none"),
            "symptoms": enriched_symptoms,
            "raw_symptoms": raw_symptom_str,
            "intake_answers": answers,
            "intake_findings": findings_tokens,
            "rounds_completed": session["rounds"],
            "status": session["status"]
        }
