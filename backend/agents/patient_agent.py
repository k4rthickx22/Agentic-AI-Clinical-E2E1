import os
import re
import json
import joblib
from pydantic import BaseModel, Field
from typing import List
from dotenv import load_dotenv
from agents.symptom_extractor import SymptomExtractor

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

load_dotenv()
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY")) if HAS_GROQ and os.getenv("GROQ_API_KEY") else None


# Multi-lingual keyword map for rule-based fallback when Groq is unconfigured or offline
MULTILINGUAL_SYMPTOM_MAP = {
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


class PatientAgent:
    _model_cache = None

    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.dirname(__file__))
        model_path = os.path.join(BASE_DIR, "models", "disease_model.pkl")
        if PatientAgent._model_cache is None:
            if os.path.exists(model_path):
                PatientAgent._model_cache = joblib.load(model_path)
            else:
                # Dynamic fallback training if model file is missing
                import csv
                from sklearn.pipeline import Pipeline
                from sklearn.feature_extraction.text import TfidfVectorizer
                from sklearn.linear_model import LogisticRegression
                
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
                        ('clf', LogisticRegression(max_iter=2000, C=5.0, solver='lbfgs', class_weight='balanced'))
                    ])
                    pipeline.fit(symptoms_list, disease_list)
                    os.makedirs(os.path.dirname(model_path), exist_ok=True)
                    joblib.dump(pipeline, model_path)
                    PatientAgent._model_cache = pipeline
                else:
                    raise FileNotFoundError(f"Neither model ({model_path}) nor training dataset ({csv_path}) was found.")

        self.model = PatientAgent._model_cache
        self.extractor = SymptomExtractor()

    def analyze_patient(self, age, gender, symptoms, allergies, conditions):
        structured_symptoms = self.extractor.extract(symptoms)

        # 1. Primary Diagnosis using our trained dataset ML model
        dataset_result = self._analyze_rule_based(age, gender, symptoms, allergies, conditions, structured_symptoms)
        top_prob = dataset_result.get("disease_probabilities", [{}])[0].get("probability", 0)

        # 2. If dataset model has good confidence (>= 0.35), USE OUR DATASET MODEL!
        if top_prob >= 0.35:
            dataset_result["source"] = "DATASET_ML_MODEL"
            return dataset_result

        # 3. ONLY IF symptom/disease is NOT in our dataset (confidence < 35%), fall back to Groq!
        if groq_client:
            try:
                groq_res = self._analyze_with_groq(age, gender, symptoms, allergies, conditions, structured_symptoms)
                groq_res["source"] = "GROQ_FALLBACK"
                return groq_res
            except Exception as e:
                print(f"PatientAgent Groq fallback exception: {e}")

        dataset_result["source"] = "DATASET_ML_MODEL"
        return dataset_result

    def _analyze_with_groq(self, age, gender, symptoms, allergies, conditions, structured_symptoms):
        prompt = f"""You are a world-class Senior Clinical Physician.
Evaluate the patient profile and reported symptoms (which may be in English, Tamil, Hindi, or any language) and determine the exact primary diagnosis and top 5 differential diagnoses.

Patient Profile:
- Age: {age}
- Gender: {gender}
- Pre-existing Conditions: {conditions}
- Known Allergies: {allergies}
- Reported Symptoms: {symptoms}

CRITICAL MEDICAL RULES:
1. Translate symptoms internally if written in Tamil, Hindi, or other languages.
2. For isolated, acute fever without specific red-flag systemic signs (e.g. "fever", "காய்ச்சல்", "fever since morning"), assign primary diagnosis to "Viral Fever" (>70% confidence). Do NOT diagnose Dengue Fever, Typhoid, or rare severe conditions unless specific cardinal features (such as petechiae, retro-orbital pain, or severe jaundice) are explicitly described.
3. For chest pain described as superficial, localized, or aggravated by movement/breathing (e.g. "pain in my left chest"), assign primary diagnosis to "Costochondritis" or "Musculoskeletal Chest Pain" or "Acid Reflux" based on clinical presentation.
4. Output STRICT JSON only (no markdown, no prose) matching this format:
{{
  "predicted_disease": "Primary Diagnosis Name",
  "disease_probabilities": [
    {{"disease": "Primary Diagnosis Name", "probability": 0.85}},
    {{"disease": "Differential Diagnosis 2", "probability": 0.10}},
    {{"disease": "Differential Diagnosis 3", "probability": 0.03}},
    {{"disease": "Differential Diagnosis 4", "probability": 0.01}},
    {{"disease": "Differential Diagnosis 5", "probability": 0.01}}
  ]
}}"""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a clinical AI agent. Always output valid JSON."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=600,
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        raw = response.choices[0].message.content
        parsed = json.loads(raw)

        predicted_disease = parsed.get("predicted_disease", "Viral Fever")
        disease_probs = parsed.get("disease_probabilities", [
            {"disease": predicted_disease, "probability": 0.85}
        ])

        # Ensure probabilities are properly sorted and formatted
        disease_probs = sorted(
            [{"disease": d.get("disease", "Unknown"), "probability": float(d.get("probability", 0.5))} for d in disease_probs],
            key=lambda x: x["probability"],
            reverse=True
        )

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

    def _normalize_symptoms(self, text: str) -> str:
        """Map Tamil / Hindi words to English keywords for TF-IDF vectorizer."""
        normalized = text.lower()
        for key, val in MULTILINGUAL_SYMPTOM_MAP.items():
            if key in text:
                normalized += f" {val}"
        return normalized

    def _analyze_rule_based(self, age, gender, symptoms, allergies, conditions, structured_symptoms):
        normalized = self._normalize_symptoms(str(symptoms))
        probs = self.model.predict_proba([normalized])[0]
        classes = self.model.classes_

        disease_probs = sorted(
            [
                {"disease": cls, "probability": float(round(prob, 4))}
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