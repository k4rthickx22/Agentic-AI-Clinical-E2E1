import os
import re
import json
import joblib
from typing import Optional, Any, Dict, List
from dotenv import load_dotenv
from agents.symptom_extractor import SymptomExtractor
from agents.clinical_judge import ClinicalJudge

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

# Multi-lingual & colloquial symptom map for consistent TF-IDF mapping
MULTILINGUAL_SYMPTOM_MAP = {
    # Colloquial & Everyday Patient Expressions
    "restless": "anxiety restless nervousness",
    "unusually restless": "anxiety",
    "stressed": "anxiety stress",
    "nervous": "anxiety nervousness",
    "burp": "acid reflux heartburn burping belching",
    "burping": "acid reflux heartburn belching",
    "sour taste": "acid reflux heartburn regurgitation",
    "acid coming up": "acid reflux heartburn regurgitation",
    "stomach burning": "acid reflux gastritis epigastric burning",
    "burning in my upper stomach": "acid reflux gastritis",
    "spicy food": "acid reflux gastritis dyspepsia",
    "sneeze": "sneezing cold allergic rhinitis",
    "exposed to dust": "allergic rhinitis sneezing cold allergy",
    "legs ache": "muscle strain leg pain sciatica osteoarthritis",
    "legs ache after walking": "muscle strain leg pain sciatica osteoarthritis",
    "legs hurt": "muscle strain leg pain osteoarthritis",
    "mucus running down": "common cold sinusitis post nasal drip",
    "mucus running down my throat": "common cold sinusitis post nasal drip",
    "uncomfortable after eating": "acid reflux gastritis dyspepsia heartburn",
    "uncomfortable after eating spicy food": "acid reflux gastritis dyspepsia heartburn",
    "increased thirst": "diabetes excessive thirst polydipsia",
    "drinking much more water": "diabetes excessive thirst polydipsia",
    "drink water frequently": "diabetes excessive thirst polydipsia",
    "feel hot": "fever heat sensation subjective fever",
    "body feels hot": "fever heat sensation subjective fever",
    "running a temperature": "fever temperature",
    "full quickly": "gastritis acid reflux dyspepsia",
    "heavy after eating": "gastritis acid reflux bloating",
    "cannot fall asleep": "insomnia sleep disorder",
    "difficulty sleeping": "insomnia sleep disorder",
    "urinate frequently": "diabetes uti frequent urination",
    "burning while urinating": "uti dysuria burning urination",
    "pain when peeing": "uti dysuria burning urination",
    "constipat": "constipation hard stool difficulty defecating",
    "constipated": "constipation hard stool difficulty defecating",
    "hard stool": "constipation hard stool",
    "toilet": "constipation bowel movement",
    "hoarse": "tonsillitis common cold laryngitis sore throat voice",
    "voice": "tonsillitis common cold voice sore throat",
    "ringing": "vertigo tinnitus ear infection",
    "dry eyes": "conjunctivitis eye strain dry eyes",
    "eyes burn": "conjunctivitis eye irritation",
    "eye is paining": "eye pain eye strain conjunctivitis",
    "eye pain": "eye pain eye strain conjunctivitis",
    "pain in my eye": "eye pain eye strain conjunctivitis",
    "pain in eye": "eye pain eye strain conjunctivitis",
    "eyes hurt": "eye pain eye strain conjunctivitis",
    "eye hurts": "eye pain eye strain conjunctivitis",
    "knee pain": "osteoarthritis joint pain knee pain",
    "severe knee pain": "osteoarthritis joint pain knee pain",
    "knee hurts": "osteoarthritis joint pain knee pain",
    "knees hurt": "osteoarthritis joint pain knee pain",
    "pain in knee": "osteoarthritis joint pain knee pain",
    "pain in my knee": "osteoarthritis joint pain knee pain",
    "toothache": "toothache dental pulpitis",
    "tooth pain": "toothache dental pulpitis",
    "teeth pain": "toothache dental pulpitis",
    "tooth hurts": "toothache dental pulpitis",
    "teeth hurt": "toothache dental pulpitis",
    "jaw pain": "tmj dysfunction jaw pain",
    "jaw clicking": "tmj dysfunction jaw pain",
    "facial pain": "trigeminal neuralgia facial pain",
    "face pain": "trigeminal neuralgia facial pain",
    "electric shock in face": "trigeminal neuralgia facial pain",
    "shoulder pain": "rotator cuff tendinitis shoulder pain",
    "shoulder hurts": "rotator cuff tendinitis shoulder pain",
    "elbow pain": "tennis elbow golfer's elbow",
    "inner elbow pain": "golfer's elbow medial epicondylitis",
    "wrist pain": "carpal tunnel de quervain wrist pain",
    "thumb pain": "de quervain tenosynovitis wrist pain",
    "hip pain": "trochanteric bursitis hip osteoarthritis",
    "buttock pain": "piriformis syndrome buttock pain",
    "flank pain": "renal colic kidney stone flank pain",
    "tailbone pain": "coccydynia tailbone pain",
    "shin pain": "shin splints medial tibial stress syndrome",
    "shins hurt": "shin splints medial tibial stress syndrome",
    "calf cramp": "calf muscle cramp gastrocnemius spasm",
    "calf cramps": "calf muscle cramp gastrocnemius spasm",
    "heel pain": "achilles tendinitis plantar fasciitis heel pain",
    "menstrual cramps": "dysmenorrhea menstrual period cramps",
    "period cramps": "dysmenorrhea menstrual period cramps",
    "burning in feet": "peripheral neuropathy burning feet",
    "pins and needles in feet": "peripheral neuropathy paresthesia",
    "all over body pain": "fibromyalgia chronic widespread pain",
    "widespread pain": "fibromyalgia chronic widespread pain",
    "burnt fingers": "superficial thermal burn fingers",
    "burnt finger": "superficial thermal burn fingers",
    "burnt my hand": "superficial thermal burn hand",
    "burned hand": "superficial thermal burn hand",
    "burnt hand": "superficial thermal burn hand",
    "burned fingers": "superficial thermal burn fingers",
    "burn injury": "superficial thermal burn",
    "playing with fire": "superficial thermal burn flame contact",
    "scalded": "superficial thermal burn scald",
    "boiling water burn": "superficial thermal burn scald",
    "hot oil burn": "superficial thermal burn hot oil",
    "தீக்காயம்": "superficial thermal burn",
    "जल गया": "superficial thermal burn",
    "हाथ जल गया": "superficial thermal burn hand",

    # Tamil
    "காய்ச்சல்": "fever",
    "காய்ச்சல் அடிக்குது": "fever",
    "நெஞ்சு வலி": "chest pain",
    "நெஞ்சில் வலி": "chest pain",
    "தலைவலி": "headache",
    "இருமல்": "cough",
    "சளி": "cold runny nose",
    "வயிறு வலி": "stomach pain abdominal ache",
    "கால் வலி": "leg pain sciatica",
    "முதுகு வலி": "lower back pain",
    "கண் சிவப்பு": "red eye conjunctivitis",
    "காது வலி": "ear pain infection",
    "மலச்சிக்கல்": "constipation",
    "தலைச்சுற்றல்": "dizziness vertigo",
    # Hindi
    "बुखार": "fever",
    "छाती में दर्द": "chest pain",
    "दर्द": "pain",
    "सिरदर्द": "headache",
    "खांसी": "cough",
    "जुकाम": "cold runny nose",
    "पेट दर्द": "stomach pain abdominal ache",
    "पीठ दर्द": "back pain",
    "चक्कर": "dizziness vertigo",
}

# Strict replacement map for banned terms, COVID-19, and harsh speculative labels
# NOTE: Keys are lowercase for matching. Values must be EXACT keys that exist in treatments.json
BANNED_DISEASE_TERMS = {
    "covid-19": "Common Cold",
    "covid": "Common Cold",
    "coronavirus": "Common Cold",
    "sars-cov-2": "Common Cold",
    "sars": "Common Cold",
    "acute upper respiratory infection": "Common Cold",
    "upper respiratory infection": "Common Cold",
    "acute otitis media": "Ear Infection",
    "otitis media": "Ear Infection",
    "allergic conjunctivitis": "Conjunctivitis",
    "acute tonsillitis": "Tonsillitis",
    "strep throat": "Tonsillitis",
    "ankle sprain (lateral)": "Ankle Sprain",
    "viral fever": "Viral Fever",
    "bacterial fever": "Bacterial Fever",
    "normal fever": "Acute Febrile Illness",
    # NOTE: do NOT rename dengue — treatments.json has a valid 'Dengue Fever' entry
    "sepsis": "Systemic Inflammatory Syndrome",
}


class PatientAgent:
    _model_cache: Optional[Any] = None

    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.dirname(__file__))
        homecare_model_path = os.path.join(BASE_DIR, "models", "homecare_model.pkl")
        disease_model_path = os.path.join(BASE_DIR, "models", "disease_model.pkl")
        model_path = homecare_model_path if os.path.exists(homecare_model_path) else disease_model_path

        if PatientAgent._model_cache is not None:
            self.model = PatientAgent._model_cache
        elif os.path.exists(model_path):
            self.model = joblib.load(model_path)
            PatientAgent._model_cache = self.model
        else:
            import csv
            from sklearn.pipeline import Pipeline
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            
            csv_path = os.path.join(BASE_DIR, "data", "homecare_training.csv")
            if not os.path.exists(csv_path):
                csv_path = os.path.join(BASE_DIR, "data", "patient_training_deep.csv")
            symptoms_list, disease_list = [], []
            if os.path.exists(csv_path):
                with open(csv_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        symptoms_list.append(row['symptoms'].strip())
                        disease_list.append(row['disease'].strip())
            
            if symptoms_list:
                pipeline = Pipeline([
                    ('tfidf', TfidfVectorizer(ngram_range=(1, 3), min_df=1, max_df=0.95, sublinear_tf=True, analyzer='word')),
                    ('clf', LogisticRegression(max_iter=2000, C=5.0, solver='lbfgs', class_weight='balanced', random_state=42))
                ])
                pipeline.fit(symptoms_list, disease_list)
                os.makedirs(os.path.dirname(model_path), exist_ok=True)
                joblib.dump(pipeline, model_path)
                PatientAgent._model_cache = pipeline
                self.model = pipeline
            else:
                raise FileNotFoundError(f"Neither model ({model_path}) nor training dataset ({csv_path}) was found.")
        self.extractor = SymptomExtractor()
        self.judge = ClinicalJudge()

    def analyze_patient(self, age, gender, symptoms, allergies, conditions):
        try:
            clean_age = int(age) if age is not None and str(age).strip() != "" else 25
            age = max(0, min(125, clean_age))
        except (ValueError, TypeError):
            age = 25

        structured_symptoms = self.extractor.extract(symptoms)
        patient_profile_input = {
            "age": age,
            "gender": gender,
            "symptoms": symptoms,
            "allergies": allergies,
            "conditions": conditions,
            "structured_symptoms": structured_symptoms
        }

        # 1. Generate Statistical ML Candidates
        ml_result = self._analyze_rule_based(age, gender, symptoms, allergies, conditions, structured_symptoms)
        ml_candidates = ml_result.get("disease_probabilities", [])

        # Quick pre-evaluation check for insufficient information to avoid slow/unnecessary API calls
        cpr = self.judge.engine.build_problem_representation(structured_symptoms, str(symptoms), patient_profile_input)
        if cpr.is_insufficient:
            evaluation = self.judge.evaluate(
                structured_symptoms=structured_symptoms,
                ml_candidates=ml_candidates,
                groq_analysis=None,
                gemini_analysis=None,
                patient_profile=patient_profile_input
            )
        else:
            # 2. Independent Groq Clinical Reasoning Engine
            groq_result = None
            try:
                groq_result = self._analyze_with_groq(age, gender, symptoms, allergies, conditions, structured_symptoms)
            except Exception as e:
                print(f"[PatientAgent] Groq clinical analysis exception: {e}")

            # 3. ClinicalJudge Multi-Engine Synthesis & Diagnostic Decision-Support
            evaluation = self.judge.evaluate(
                structured_symptoms=structured_symptoms,
                ml_candidates=ml_candidates,
                groq_analysis=groq_result,
                gemini_analysis=None,
                patient_profile=patient_profile_input
            )

        final_profile = {
            "age": age,
            "gender": gender,
            "symptoms": symptoms,
            "structured_symptoms": structured_symptoms,
            "allergies": allergies,
            "conditions": conditions,
            "predicted_disease": evaluation["disease"],
            "flag": evaluation["flag"],
            "diagnostic_confidence": evaluation["diagnostic_confidence"],
            "ml_confidence": evaluation["ml_confidence"],
            "llm_agreement_status": evaluation["llm_agreement_status"],
            "insufficient_information": evaluation.get("insufficient_information", False),
            "supporting_evidence": evaluation.get("supporting_evidence", []),
            "contradicting_evidence": evaluation.get("contradicting_evidence", []),
            "missing_information": evaluation.get("missing_information", []),
            "disease_probabilities": evaluation["differential_diagnoses"] if evaluation["differential_diagnoses"] else ml_candidates[:5],
            "cpr": evaluation.get("cpr"),
            "confidence_note": evaluation.get("confidence_note", ""),
            "flag_note": evaluation.get("flag_note", ""),
            "source": f"HYBRID_CLINICAL_AI ({evaluation['llm_agreement_status']})"
        }

        return self._sanitize_result(final_profile)


    def _sanitize_disease_name(self, name: str) -> str:
        """Sanitizes extreme / harsh labels, removes COVID-19, and canonicalizes parenthetical aliases."""
        clean = name.strip()
        lower = clean.lower()
        for banned_k, safe_v in BANNED_DISEASE_TERMS.items():
            if banned_k in lower:
                return safe_v
        if "urinary tract infection" in lower or lower == "uti":
            return "UTI"
        if "common cold" in lower:
            return "Common Cold"
        if "tension" in lower and "headache" in lower:
            return "Tension Headache"
        if "osteoarth" in lower:
            return "Osteoarthritis"
        if "muscle" in lower and "strain" in lower:
            return "Muscle Strain"
        if "viral fever" in lower:
            return "Viral Fever"
        if "normal fever" in lower:
            return "Acute Febrile Illness"
        if "acid reflux" in lower or "gerd" in lower or "dyspepsia" in lower:
            return "Acid Reflux"
        if "bronchitis" in lower:
            return "Bronchitis"
        if "sinusitis" in lower:
            return "Sinusitis"
        if "gastroenteritis" in lower:
            return "Gastroenteritis"
        if "eye strain" in lower or "asthenopia" in lower:
            return "Eye Strain"
        if "conjunctiv" in lower:
            return "Conjunctivitis"
        if "allergic rhinitis" in lower:
            return "Allergic Rhinitis"
        if any(w in lower for w in ["thermal burn", "superficial burn", "minor burn", "burn injury", "burnt finger", "burnt hand", "scald"]):
            return "Superficial Thermal Burn"
        if "(" in clean:
            clean = clean.split("(")[0].strip()
        return clean

    def _sanitize_result(self, res: Dict[str, Any]) -> Dict[str, Any]:
        """Cleans and deduplicates primary diagnosis and differential candidates while preserving structured evidence."""
        if "predicted_disease" in res:
            res["predicted_disease"] = self._sanitize_disease_name(res["predicted_disease"])

        if "disease_probabilities" in res and isinstance(res["disease_probabilities"], list):
            cleaned_diffs = []
            seen = set()
            for d in res["disease_probabilities"]:
                orig_name = d.get("disease") or d.get("condition", "")
                sanitized_name = self._sanitize_disease_name(orig_name)
                norm_key = sanitized_name.lower().replace("-", " ").replace("acute", "").strip()
                if sanitized_name and norm_key not in seen:
                    seen.add(norm_key)
                    # Preserve all structured differential fields
                    cleaned_item = dict(d)
                    cleaned_item["disease"] = sanitized_name
                    cleaned_item["condition"] = sanitized_name
                    score = d.get("evidence_score", d.get("probability", 0.1))
                    cleaned_item["probability"] = round(float(score), 4)
                    cleaned_item["evidence_score"] = round(float(score), 4)
                    cleaned_diffs.append(cleaned_item)
            
            # Ensure at least 3–5 differentials are populated
            symptoms_str = str(res.get("symptoms", "")).lower()
            if any(kw in symptoms_str for kw in ["burn injury", "burnt", "fire", "flame", "scald", "boiling water", "hot oil", "hot pan"]) or (bool(re.search(r"\b(?:burns?|burnt|burned)\b", symptoms_str)) and "burning" not in symptoms_str):
                fallback_diffs = ["Superficial Thermal Burn", "Contact Dermatitis", "Chemical Burn", "Cellulitis"]
            elif any(kw in symptoms_str for kw in ["urin", "pee", "bladder", "dysuria"]) or ("burning" in symptoms_str and "urin" in symptoms_str):
                fallback_diffs = ["UTI", "Kidney Stone", "Cystitis", "Pyelonephritis"]
            elif any(kw in symptoms_str for kw in ["eye", "vision", "ocular"]):
                fallback_diffs = ["Eye Strain", "Conjunctivitis", "Dry Eye Syndrome", "Blepharitis"]
            elif any(kw in symptoms_str for kw in ["stomach", "vomit", "diarrhea", "abdomen", "acid", "reflux", "epigastric"]):
                fallback_diffs = ["Gastritis", "Acid Reflux", "Gastroenteritis", "Constipation", "Peptic Ulcer"]
            elif any(kw in symptoms_str for kw in ["fever", "temperature", "chills", "pyrexia"]):
                fallback_diffs = ["Viral Fever", "Acute Febrile Illness", "Influenza", "Dengue Fever", "Malaria", "Typhoid Fever"]
            elif any(kw in symptoms_str for kw in ["tooth", "teeth", "toothache", "gums"]):
                fallback_diffs = ["Toothache / Dental Pulpitis", "Dental Pulpitis", "Gingivitis", "Sinusitis"]
            elif any(kw in symptoms_str for kw in ["jaw", "tmj", "chewing"]):
                fallback_diffs = ["Temporomandibular Joint (TMJ) Dysfunction", "Tension Headache", "Toothache / Dental Pulpitis"]
            elif any(kw in symptoms_str for kw in ["face", "facial", "trigeminal"]):
                fallback_diffs = ["Trigeminal Neuralgia", "Tension Headache", "Sinusitis"]
            elif any(kw in symptoms_str for kw in ["shin", "shins"]):
                fallback_diffs = ["Shin Splints", "Muscle Strain", "Osteoarthritis"]
            elif any(kw in symptoms_str for kw in ["calf", "calves", "cramp in calf"]):
                fallback_diffs = ["Calf Muscle Cramp", "Muscle Strain", "Achilles Tendinitis"]
            elif any(kw in symptoms_str for kw in ["heel", "heels", "achilles"]):
                fallback_diffs = ["Achilles Tendinitis", "Plantar Fasciitis", "Ankle Sprain"]
            elif any(kw in symptoms_str for kw in ["wrist", "thumb"]):
                fallback_diffs = ["De Quervain Tenosynovitis", "Carpal Tunnel Syndrome", "Tennis Elbow"]
            elif any(kw in symptoms_str for kw in ["elbow"]):
                fallback_diffs = ["Tennis Elbow", "Golfer's Elbow", "Muscle Strain"]
            elif any(kw in symptoms_str for kw in ["shoulder"]):
                fallback_diffs = ["Rotator Cuff Tendinitis", "Shoulder Pain", "Neck Pain"]
            elif any(kw in symptoms_str for kw in ["hip", "trochanter", "buttock", "piriformis"]):
                fallback_diffs = ["Trochanteric Bursitis", "Piriformis Syndrome", "Hip Osteoarthritis", "Sciatica"]
            elif any(kw in symptoms_str for kw in ["tailbone", "coccyx"]):
                fallback_diffs = ["Coccydynia", "Lower Back Pain", "Muscle Strain"]
            elif any(kw in symptoms_str for kw in ["flank", "kidney stone"]):
                fallback_diffs = ["Renal Colic", "UTI", "Lower Back Pain"]
            elif any(kw in symptoms_str for kw in ["period", "menstrual", "menses"]):
                fallback_diffs = ["Dysmenorrhea", "Abdominal Colic", "Gastritis"]
            elif any(kw in symptoms_str for kw in ["burning feet", "pins and needles", "neuropathy"]):
                fallback_diffs = ["Peripheral Neuropathy", "Sciatica", "Plantar Fasciitis"]
            elif any(kw in symptoms_str for kw in ["fibromyalgia", "widespread", "all over body"]):
                fallback_diffs = ["Fibromyalgia", "Osteoarthritis", "Muscle Strain"]
            elif any(kw in symptoms_str for kw in ["knee"]):
                fallback_diffs = ["Osteoarthritis", "Knee Joint Pain", "Patellar Tendinitis", "Ankle Sprain"]
            elif any(kw in symptoms_str for kw in ["headache", "migraine", "head pain", "dizzy"]):
                fallback_diffs = ["Tension Headache", "Sinus Headache", "Migraine", "Sinusitis", "Hypertension"]
            elif any(kw in symptoms_str for kw in ["joint", "knee", "back", "muscle", "body pain", "body ache", "soreness", "stiffness"]):
                fallback_diffs = ["Osteoarthritis", "Muscle Strain", "Lower Back Pain", "Neck Pain", "Costochondritis"]
            else:
                fallback_diffs = ["Common Cold", "Bronchitis", "Sinusitis", "Allergic Rhinitis", "Viral Pharyngitis"]
            for fb in fallback_diffs:
                if len(cleaned_diffs) >= 5:
                    break
                fb_norm = fb.lower().replace("-", " ").replace("acute", "").strip()
                if fb_norm not in seen:
                    seen.add(fb_norm)
                    cleaned_diffs.append({
                        "disease": fb,
                        "condition": fb,
                        "probability": 0.05,
                        "evidence_score": 0.05,
                        "rank": len(cleaned_diffs) + 1,
                        "certainty": "possible",
                        "status": "possible",
                        "supporting_findings": [],
                        "contradictory_findings": [],
                        "missing_information": [],
                        "risk_factors": [],
                        "red_flags": [],
                        "evidence_sources": ["fallback_differential"],
                        "reasoning_summary": f"Considered as differential alternative based on broad symptom pattern."
                    })

            for rank_idx, item in enumerate(cleaned_diffs):
                item["rank"] = rank_idx + 1

            res["disease_probabilities"] = cleaned_diffs[:5]

        return res

    def _analyze_with_groq(self, age, gender, symptoms, allergies, conditions, structured_symptoms) -> Optional[Dict[str, Any]]:
        from services.llm_provider import llm_provider
        prompt = self._build_clinical_prompt(age, gender, symptoms, allergies, conditions)
        system_prompt = "You are a world-class Senior Clinical Physician. You analyze symptoms with high diagnostic accuracy and output JSON only. NEVER output COVID-19 or harsh alarming words."
        
        res_data = llm_provider._call_groq_json(prompt, system_prompt)
        if res_data and "predicted_disease" in res_data and "disease_probabilities" in res_data:
            res_data["age"] = age
            res_data["gender"] = gender
            res_data["symptoms"] = symptoms
            res_data["structured_symptoms"] = structured_symptoms
            res_data["allergies"] = allergies
            res_data["conditions"] = conditions
            res_data["source"] = f"AI_DOCTOR_{res_data.get('_llm_source', 'GROQ')}"
            return res_data
        return None


    def _build_clinical_prompt(self, age, gender, symptoms, allergies, conditions) -> str:
        return f"""Evaluate the patient profile, reported symptoms, and clinical findings to determine the primary clinical diagnosis and top 5 differential diagnoses matching standard clinical practice.

Patient Profile:
- Age: {age}
- Gender: {gender}
- Pre-existing Conditions: {conditions}
- Known Allergies: {allergies}
- Reported Symptoms & Intake Findings: {symptoms}

CRITICAL CLINICAL REASONING RULES:
1. BANNED TERMS: NEVER mention 'COVID-19', 'COVID', 'Coronavirus', or 'SARS-CoV-2' under any circumstance.
2. Calm Professional Terminology: Use standard, reassuring clinical terms (e.g. 'Common Cold', 'Acute Upper Respiratory Infection', 'Acute Bronchitis', 'Influenza', 'Acid Reflux', 'Gastritis', 'Gastroenteritis', 'Migraine', 'Tension Headache', 'Costochondritis', 'Asthma', 'UTI', 'Diabetes Type 2', 'Hypertension', 'Osteoarthritis', 'Lower Back Pain', 'Anxiety', 'Insomnia').
3. Multilingual Support: Accurately understand symptoms in English, Tamil, Hindi, or conversational patient language.
4. Clinical Nuance:
   - For acute fever with little/mild cough from morning: Diagnose 'Acute Upper Respiratory Infection' or 'Common Cold' (with Paracetamol 500mg as first-line antipyretic/analgesic + steam inhalation/warm fluids).
   - For stomach burning / acid coming up: Diagnose 'Acid Reflux' or 'Gastritis'.
   - For loose motions / watery stools: Diagnose 'Gastroenteritis'.
   - For chest wall pain tender to touch: Diagnose 'Costochondritis'.
   - For burning urination: Diagnose 'UTI'.
   - For throbbing one-sided headache with light sensitivity: Diagnose 'Migraine'.
   - For thermal trauma, fire contact, burnt fingers/hand, hot liquid scald, or hot pan contact: Diagnose 'Superficial Thermal Burn' (with immediate cool running tap water irrigation 10-20 min + topical soothing/antimicrobial ointment + sterile non-adherent dressing + oral paracetamol). NEVER diagnose Peripheral Neuropathy for thermal burn injuries.
5. Output STRICT JSON only:
{{
  "predicted_disease": "Primary Diagnosis Name",
  "disease_probabilities": [
    {{"disease": "Primary Diagnosis Name", "probability": 0.75}},
    {{"disease": "Differential Candidate 2", "probability": 0.12}},
    {{"disease": "Differential Candidate 3", "probability": 0.07}},
    {{"disease": "Differential Candidate 4", "probability": 0.04}},
    {{"disease": "Differential Candidate 5", "probability": 0.02}}
  ]
}}"""

    def _normalize_symptoms(self, text: str) -> str:
        """Map colloquial, Tamil, and Hindi words to English keywords for TF-IDF vectorizer."""
        normalized = text.lower()
        for key, val in MULTILINGUAL_SYMPTOM_MAP.items():
            if key in text:
                normalized += f" {val}"
        return normalized

    def _analyze_rule_based(self, age, gender, symptoms, allergies, conditions, structured_symptoms):
        normalized = self._normalize_symptoms(str(symptoms))
        if self.model and hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba([normalized])[0]
            classes = self.model.classes_
        else:
            probs = [1.0]
            classes = ["Acute Febrile Illness"]

        disease_probs = sorted(
            [
                {"disease": str(cls), "probability": round(float(prob), 4)}
                for cls, prob in zip(classes, probs)
            ],
            key=lambda x: x["probability"],
            reverse=True
        )

        predicted_disease = disease_probs[0]["disease"]

        return {
            "age": age,
            "gender": gender,
            "symptoms": symptoms,
            "structured_symptoms": structured_symptoms,
            "allergies": allergies,
            "conditions": conditions,
            "predicted_disease": predicted_disease,
            "disease_probabilities": disease_probs[:5]
        }