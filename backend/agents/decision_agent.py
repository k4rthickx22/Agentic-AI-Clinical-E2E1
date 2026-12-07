import os
import json
import csv
from agents.clinical_reference import get_recommended_lab_tests


# Map ML model class names → treatment lookup keys
DISEASE_ALIASES = {
    # Core diseases
    "Normal Fever": "Normal Fever",
    "Viral Fever": "Viral Fever",
    "Bacterial Fever": "Bacterial Fever",
    "Common Cold": "Common Cold",
    "Dengue Fever": "Dengue Fever",
    "Dengue": "Dengue Fever",
    "Typhoid Fever": "Typhoid Fever",
    "Typhoid": "Typhoid Fever",
    "Malaria": "Malaria",
    "Pneumonia": "Pneumonia",
    "Asthma": "Asthma",
    "Anemia": "Anemia",
    "Anaemia": "Anemia",
    # Diabetes variants
    "Diabetes": "Diabetes Type 2",
    "Diabetes Type 2": "Diabetes Type 2",
    "Diabetes Type 1": "Diabetes Type 1",
    "Prediabetes": "Prediabetes",
    "Pre-diabetes": "Prediabetes",
    # Hypertension
    "Hypertension": "Hypertension",
    "High Blood Pressure": "Hypertension",
    # Respiratory
    "Influenza": "Influenza",
    "Flu": "Influenza",
    "Bronchitis": "Bronchitis",
    # Headache types
    "Migraine": "Migraine",
    "Tension Headache": "Tension Headache",
    "Tension-Type Headache": "Tension Headache",
    "Cluster Headache": "Cluster Headache",
    "Sinus Headache": "Sinus Headache",
    # Infections
    "Bacterial Infection": "Bacterial Fever",
    "UTI": "UTI",
    "Urinary Tract Infection": "UTI",
    # Digestive
    "Gastritis": "Gastritis",
    "Gastroenteritis": "Gastroenteritis",
    "Stomach Flu": "Gastroenteritis",
    # Thyroid
    "Hypothyroidism": "Hypothyroidism",
    "Hyperthyroidism": "Hyperthyroidism",
    # Skin
    "Skin Allergy": "Skin Allergy",
    "Urticaria": "Skin Allergy",
    "Acute urticaria (allergic)": "Skin Allergy",
    "Acute Urticaria": "Skin Allergy",
    "Eczema": "Skin Allergy",
    "Contact Dermatitis": "Skin Allergy",
    # Chest & Musculoskeletal
    "Costochondritis": "Costochondritis",
    "Chest Pain": "Costochondritis",
    "Musculoskeletal Chest Pain": "Costochondritis",
    "Acid Reflux": "Acid Reflux",
    "GERD": "Acid Reflux",
    "Knee Pain": "Knee Pain",
    "Lower Back Pain": "Lower Back Pain",
    "Back Pain": "Lower Back Pain",
    "Muscle Strain": "Muscle Strain",
    "Ankle Sprain": "Ankle Sprain",
    "Plantar Fasciitis": "Plantar Fasciitis",
    "Tennis Elbow": "Tennis Elbow",
    "Sciatica": "Sciatica",
    "Osteoarthritis": "Osteoarthritis",
    "Carpal Tunnel Syndrome": "Carpal Tunnel Syndrome",
    "Neck Pain": "Neck Pain",
    "Shoulder Pain": "Shoulder Pain",
    # EENT
    "Ear Infection": "Ear Infection",
    "Conjunctivitis": "Conjunctivitis",
    "Tonsillitis": "Tonsillitis",
    "Sinusitis": "Sinusitis",
    # GI & Mental Health & General
    "Constipation": "Constipation",
    "Haemorrhoids": "Haemorrhoids",
    "Hemorrhoids": "Haemorrhoids",
    "Irritable Bowel Syndrome": "Irritable Bowel Syndrome",
    "IBS": "Irritable Bowel Syndrome",
    "Insomnia": "Insomnia",
    "Anxiety": "Anxiety",
    "Vertigo": "Vertigo",
}


class DecisionAgent:
    """
    Final treatment decision agent.
    Uses treatments.json (comprehensive) and drugs.csv (drug-level details)
    to build a complete, personalized treatment plan.
    """

    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.dirname(__file__))
        treatments_path = os.path.join(BASE_DIR, "data", "treatments.json")
        drugs_path = os.path.join(BASE_DIR, "data", "drugs.csv")

        # Load comprehensive treatment data
        try:
            with open(treatments_path, encoding="utf-8") as f:
                self.treatments = json.load(f)
        except Exception:
            self.treatments = {}

        # Load drugs.csv as a lookup: disease -> list of drug records
        self.drugs_db: dict = {}
        try:
            with open(drugs_path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    disease = row.get("disease", "").strip()
                    if disease not in self.drugs_db:
                        self.drugs_db[disease] = []
                    self.drugs_db[disease].append({
                        "drug_name": row.get("drug_name", "").strip(),
                        "dosage": row.get("dosage", "").strip(),
                        "min_age": int(row.get("min_age", 0) or 0),
                        "max_age": int(row.get("max_age", 99) or 99),
                        "allergy": row.get("allergy", "None").strip(),
                        "effectiveness_score": float(row.get("effectiveness_score", 7) or 7),
                    })
        except Exception as e:
            print(f"DecisionAgent: could not load drugs.csv — {e}")

    def _resolve_disease(self, disease: str) -> str:
        """Normalize disease name via alias map, case-insensitive fallback."""
        if disease in DISEASE_ALIASES:
            return DISEASE_ALIASES[disease]
        # Fuzzy: try case-insensitive match
        for key, value in DISEASE_ALIASES.items():
            if key.lower() == disease.lower():
                return value
        # Partial keyword matching
        dl = disease.lower()
        if "costochondritis" in dl or "rib pain" in dl: return "Costochondritis"
        if "chest pain" in dl or "chest pressure" in dl: return "Musculoskeletal Chest Pain"
        if "dengue" in dl: return "Dengue Fever"
        if "typhoid" in dl or "enteric" in dl: return "Typhoid Fever"
        if "malaria" in dl or "plasmodium" in dl: return "Malaria"
        if "type 1" in dl and ("diabet" in dl): return "Diabetes Type 1"
        if "type 2" in dl and ("diabet" in dl): return "Diabetes Type 2"
        if "prediabet" in dl or "pre-diabet" in dl: return "Prediabetes"
        if "diabet" in dl: return "Diabetes Type 2"
        if "influenza" in dl or " flu" in dl: return "Influenza"
        if "bronchit" in dl: return "Bronchitis"
        if "migraine" in dl: return "Migraine"
        if "tension headache" in dl: return "Tension Headache"
        if "cluster headache" in dl: return "Cluster Headache"
        if "sinus headache" in dl or "sinusitis" in dl: return "Sinus Headache"
        if "uti" in dl or "urinary tract" in dl or "cystitis" in dl: return "UTI"
        if "hypothyroid" in dl: return "Hypothyroidism"
        if "hyperthyroid" in dl or "graves" in dl: return "Hyperthyroidism"
        if "skin allerg" in dl or "urticaria" in dl or "eczema" in dl or "dermatitis" in dl: return "Skin Allergy"
        if "gastroenteritis" in dl or "stomach flu" in dl: return "Gastroenteritis"
        if "acute viral fever" in dl or "viral fever" in dl: return "Viral Fever"
        if "normal fever" in dl: return "Normal Fever"
        if "fever" in dl: return "Viral Fever"
        if "bacteria" in dl or "bacterial fever" in dl: return "Bacterial Fever"
        if "cold" in dl: return "Common Cold"
        if "pneumonia" in dl: return "Pneumonia"
        if "asthma" in dl: return "Asthma"
        if "anemia" in dl or "anaemia" in dl: return "Anemia"
        if "hypertension" in dl or "blood pressure" in dl: return "Hypertension"
        if "gastritis" in dl or "gastric" in dl: return "Gastritis"
        return disease

    def _pick_best_drug_from_csv(self, disease: str, patient_age: int, patient_allergies: str) -> dict | None:
        """Pick the best matching drug for this patient from drugs.csv."""
        candidates = self.drugs_db.get(disease, [])
        if not candidates:
            return None

        allergies_lower = str(patient_allergies).lower()

        # Filter by age range and allergy safety
        safe = [
            d for d in candidates
            if (patient_age is None or d["min_age"] <= patient_age <= d["max_age"])
            and (d["allergy"] == "None" or d["allergy"].lower() not in allergies_lower)
        ]

        if not safe:
            safe = candidates  # if all filtered, use all

        # Sort by effectiveness descending
        safe.sort(key=lambda x: x["effectiveness_score"], reverse=True)
        return safe[0] if safe else None

    def _call_api_fallback_for_treatment(self, disease: str, symptoms: str = "", age: int = None, allergies: str = "none", conditions: str = "none") -> dict:
        """
        Dynamic LLM API Fallback for Drug, Dosage, Duration, and Treatment Plan
        tailored to patient-reported symptoms and primary diagnosis when dataset matches are missing.
        """
        try:
            from api.diagnosis_api import groq_client, call_groq
            if not groq_client:
                return {}

            prompt = f"""You are Dr. MedAI, an expert clinical physician assistant.
Provide a personalized medical treatment plan for the following patient based on their primary diagnosis and reported symptoms:

PATIENT CASE DETAILS:
- Primary Diagnosis: {disease}
- Patient-Reported Symptoms: {symptoms if symptoms else 'General symptoms of ' + disease}
- Patient Age: {age}
- Pre-existing Conditions: {conditions}
- Known Allergies: {allergies}

REQUIREMENTS FOR JSON RESPONSE:
1. "drug": Recommend the most effective first-line medication name and strength tailored to {disease} and symptoms ({symptoms}).
2. "dosage": State exact daily dosing instructions, administration timing relative to food, and safety limits.
3. "duration": State explicit duration of treatment course (e.g. 3-5 days, 7 days, or ongoing maintenance).
4. "treatment_plan": Provide a 6-step actionable clinical plan array:
   - Step 1: Clinical Confirmation & Baseline Assessment for {disease}
   - Step 2: Pharmacotherapy Initiation (exact drug & dosage)
   - Step 3: Treatment Schedule & Duration Protocol
   - Step 4: Symptom-Specific Relief & Supportive Care for {symptoms}
   - Step 5: Daily Symptom & Vital Tracking
   - Step 6: Red Flags & Emergency Escalation

Return ONLY a valid JSON object with this exact structure:
{{
  "disease": "{disease}",
  "drug": "First-line medication name and strength",
  "dosage": "Exact dosage instructions",
  "duration": "Treatment duration course",
  "treatment_plan": [
    "Step 1: Clinical Confirmation & Baseline Assessment",
    "Step 2: Start prescribed medication at exact dose",
    "Step 3: Treatment Schedule & Duration Protocol",
    "Step 4: Symptom-Specific Relief & Supportive Care",
    "Step 5: Daily Symptom & Vital Tracking",
    "Step 6: Red Flags & Emergency Escalation"
  ]
}}"""
            response = call_groq(
                groq_client,
                messages=[
                    {"role": "system", "content": "You are a clinical physician assistant. Output valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                model_type="large",
                max_tokens=800,
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            raw = response.choices[0].message.content
            try:
                parsed = json.loads(raw)
            except Exception:
                import re as _re
                match = _re.search(r'\{.*\}', raw, _re.DOTALL)
                parsed = json.loads(match.group()) if match else {}
            return parsed if isinstance(parsed, dict) else {}
        except Exception as e:
            print(f"[DecisionAgent] LLM API Fallback error: {e}")
            return {}

    def make_decision(self, profile: dict, ranked_drugs: list) -> dict:
        """
        Select the best treatment plan from ranked_drugs with fallback to treatments.json & Groq LLM API.
        """
        predicted_disease = profile.get("predicted_disease", "Unknown")
        symptoms = str(profile.get("symptoms", ""))
        resolved = self._resolve_disease(predicted_disease)
        age = profile.get("age")
        if age is not None:
            try:
                age = int(age)
            except (ValueError, TypeError):
                age = None
        allergies = str(profile.get("allergies", ""))
        conditions = str(profile.get("conditions", ""))

        # Fetch full treatment from JSON (safely guarantee a dict is returned)
        treatment_data = self.treatments.get(resolved) or self.treatments.get(predicted_disease)
        if not isinstance(treatment_data, dict):
            treatment_data = {}

        # Fetch best drug from CSV for this patient
        csv_drug = self._pick_best_drug_from_csv(resolved, age, allergies)

        # Determine recommended drug (prefer CSV > JSON > Category-based OTC)
        recommended_drug = (
            csv_drug["drug_name"] if csv_drug
            else treatment_data.get("drug")
        )

        api_fallback = {}
        if not recommended_drug or recommended_drug in ("Consult a physician", "Consult physician"):
            api_fallback = self._call_api_fallback_for_treatment(resolved, symptoms, age, allergies, conditions)
            recommended_drug = api_fallback.get("drug") or self._get_fallback_drug(resolved)

        # Antibiotic Stewardship Validation (NICE/WHO/ICMR Guidelines)
        # Prevent antibiotic recommendations for uncomplicated viral conditions or unconfirmed febrile syndromes
        UNCOMPLICATED_VIRAL_CONDITIONS = {
            "Common Cold", "Acute Upper Respiratory Infection", "Viral Fever",
            "Acute Bronchitis", "Bronchitis", "Influenza", "Viral Pharyngitis", "Allergic Rhinitis",
            "Sinus Headache", "Tension Headache", "Migraine", "Normal Fever"
        }
        ANTIBIOTIC_KEYWORDS = (
            "amoxicillin", "azithromycin", "ciprofloxacin", "augmentin", "doxycycline",
            "cephalexin", "clarithromycin", "amoxicillin-clavulanate", "levofloxacin",
            "ceftriaxone", "cotrimoxazole", "metronidazole"
        )
        
        # If acute viral condition, or unconfirmed febrile presentation, withhold routine empirical antibiotics
        certainty_flag = profile.get("flag", "possible")
        is_unconfirmed = certainty_flag in ("possible", "suspected", "insufficient_information")
        
        if (resolved in UNCOMPLICATED_VIRAL_CONDITIONS or (resolved == "Bacterial Fever" and is_unconfirmed)) and recommended_drug:
            if any(ab in recommended_drug.lower() for ab in ANTIBIOTIC_KEYWORDS):
                # Replace with evidence-based supportive care and antipyretic relief
                if treatment_data.get("drug") and not any(ab in treatment_data["drug"].lower() for ab in ANTIBIOTIC_KEYWORDS):
                    recommended_drug = treatment_data["drug"]
                else:
                    recommended_drug = "Symptomatic supportive care (Antibiotics not indicated for uncomplicated or unconfirmed viral/febrile illness)"
                    if treatment_data.get("dosage"):
                        # If dosage had antibiotics, clean it
                        dosage = "Symptomatic relief (e.g. Paracetamol as needed for fever/pain) | Adequate oral hydration"

        # Build dosage string
        if csv_drug and csv_drug.get("dosage"):
            dosage = f"{csv_drug['drug_name']} {csv_drug['dosage']}"
            if treatment_data.get("dosage"):
                dosage = treatment_data["dosage"]
        else:
            dosage = treatment_data.get("dosage") or api_fallback.get("dosage") or self._get_fallback_dosage(resolved, recommended_drug)

        duration = treatment_data.get("duration") or api_fallback.get("duration") or self._get_fallback_duration(resolved)
        lifestyle = treatment_data.get("lifestyle", [])
        if isinstance(lifestyle, list):
            lifestyle = [l.get("tip", l.get("description", str(l))) if isinstance(l, dict) else str(l) for l in lifestyle]
        if not lifestyle or not isinstance(lifestyle, list) or len(lifestyle) == 0:
            lifestyle = self._get_fallback_lifestyle(resolved)

        explanation = treatment_data.get("explanation", f"Evidence-based clinical treatment plan for {resolved}.")
        when_to_seek_care = treatment_data.get("when_to_seek_care", "Consult a healthcare provider immediately if symptoms worsen, high fever develops, or severe shortness of breath occurs.")

        # Build warnings
        warnings = self._build_warnings(profile, recommended_drug, resolved)

        # Diagnostic Blood / Laboratory Test Assessment
        recommended_lab_tests = get_recommended_lab_tests(resolved, symptoms)

        # Build step-by-step plan (prefer JSON treatment_plan > API Fallback > Rule-based Plan)
        json_plan = treatment_data.get("treatment_plan") or api_fallback.get("treatment_plan")
        if isinstance(json_plan, list) and len(json_plan) > 0:
            treatment_plan = json_plan
        else:
            treatment_plan = self._build_treatment_plan(resolved, recommended_drug, dosage, duration, recommended_lab_tests)

        # Extract Authorised Healthcare Guideline Metadata
        guideline_citation = treatment_data.get("guideline_citation", "WHO Standard Treatment Guidelines for Clinical Management (2022)")
        icd10_code = treatment_data.get("icd10_code", "R69")
        evidence_level = treatment_data.get("evidence_level", "B")
        data_sources = treatment_data.get("data_sources", ["WHO ICD-10", "CDC Guidelines", "ICMR Guidelines"])

        return {
            "predicted_disease": resolved,
            "recommended_drug": recommended_drug,
            "dosage": dosage,
            "duration": duration,
            "lifestyle": lifestyle,
            "explanation": explanation,
            "when_to_seek_care": when_to_seek_care,
            "warnings": warnings,
            "treatment_plan": treatment_plan,
            "guideline_citation": guideline_citation,
            "icd10_code": icd10_code,
            "evidence_level": evidence_level,
            "data_sources": data_sources,
            "recommended_lab_tests": recommended_lab_tests,
        }

    def _get_fallback_drug(self, disease: str) -> str:
        dl = disease.lower()
        if "costochondritis" in dl or "chest pain" in dl or "rib pain" in dl:
            return "Ibuprofen 400mg"
        if "dengue" in dl or "typhoid" in dl or "malaria" in dl or "fever" in dl or "headache" in dl or "cold" in dl or "flu" in dl:
            return "Paracetamol 650mg"
        if "pneumonia" in dl:
            return "Amoxicillin 500mg (Physician prescription required)"
        if "bronchit" in dl or "cough" in dl or "respiratory" in dl:
            return "Guaifenesin 400mg (Hydration & steam inhalation)"
        if "reflux" in dl or "gastric" in dl or "acidity" in dl or "gerd" in dl or "ulcer" in dl:
            return "Pantoprazole 40mg"
        if "diarrhea" in dl or "gastroenteritis" in dl or "food poisoning" in dl:
            return "Oral Rehydration Salts (ORS) + Zinc 20mg"
        if "uti" in dl or "urinary" in dl or "bladder" in dl:
            return "Nitrofurantoin 100mg"
        if "allergy" in dl or "skin" in dl or "rash" in dl or "hives" in dl:
            return "Cetirizine 10mg"
        if "diabet" in dl:
            return "Metformin 500mg"
        if "hypertension" in dl or "high bp" in dl or "blood pressure" in dl:
            return "Amlodipine 5mg"
        if "migraine" in dl:
            return "Naproxen 500mg"
        return "Paracetamol 500mg"

    def _get_fallback_dosage(self, disease: str, drug: str) -> str:
        d = drug.lower()
        if "paracetamol" in d:
            return "650mg every 6 hours after food as needed (maximum 4g per day)"
        if "ibuprofen" in d:
            return "400mg every 8 hours with food or milk (maximum 1.2g per day)"
        if "pantoprazole" in d or "omeprazole" in d:
            return "40mg once daily in the morning 30 minutes before breakfast"
        if "amoxicillin" in d:
            return "500mg three times daily after meals at 8-hour intervals"
        if "cetirizine" in d:
            return "10mg once daily at bedtime"
        if "metformin" in d:
            return "500mg twice daily with morning and evening meals"
        if "amlodipine" in d:
            return "5mg once daily in the morning"
        if "ors" in d or "rehydration" in d:
            return "Dissolve 1 sachet in 1 liter clean water; drink 200ml after each loose stool"
        return "Take 1 tablet as prescribed after food with a full glass of water"

    def _get_fallback_duration(self, disease: str) -> str:
        dl = disease.lower()
        if any(c in dl for c in ["dengue", "pneumonia", "typhoid", "malaria", "sepsis", "bacterial", "chest pain", "cardiac", "stroke", "meningitis", "cluster"]):
            return "Immediate: Consult nearby hospital or doctor immediately"
        if any(c in dl for c in ["diabet", "hypertension", "thyroid", "asthma", "anemia", "chronic", "osteoarth"]):
            return "Immediate: Consult doctor for prescription & management plan (Do not self-treat)"
        return "2–3 days (consult nearby doctor if symptoms persist)"

    def _get_fallback_lifestyle(self, disease: str) -> list:
        dl = disease.lower()
        if "gastrit" in dl or "reflux" in dl or "gerd" in dl or "ulcer" in dl or "acidity" in dl:
            return [
                "Eat smaller, more frequent, evenly spaced meals — avoid prolonged fasting, skipped meals, or heavy feasts",
                "Eliminate gastric mucosal irritants: avoid deeply fried, oily, spicy, acidic foods, citrus fruits, and carbonated sodas",
                "Remain upright for at least 2 to 3 hours after eating — never lie down immediately following a meal",
                "Elevate the head of your bed by 15 to 20 cm (6 to 8 inches) using bed risers or a wedge cushion",
                "Completely abstain from tobacco smoking and alcohol consumption, both of which erode the protective gastric lining",
                "Practice daily relaxation techniques (slow diaphragmatic breathing, meditation) as stress markedly spikes gastric acid production"
            ]
        if "gastroenter" in dl or "diarrhea" in dl or "vomit" in dl:
            return [
                "Drink Oral Rehydration Solution (ORS) and clean fluids in small frequent sips to maintain optimal hydration and electrolyte balance",
                "Adopt the gentle BRAT diet (Bananas, Rice, Applesauce, Toast) once oral intake is tolerated",
                "Avoid dairy products, high-fat foods, spicy dishes, and caffeinated beverages until fully recovered",
                "Wash hands rigorously with soap and running water for 20 seconds after every bathroom visit",
                "Rest the digestive tract by eating small, bland portions at room temperature"
            ]
        if "costochondritis" in dl or "chest pain" in dl:
            return [
                "Apply warm compresses to the tender chest area for 15-20 minutes 2-3 times daily",
                "Avoid heavy lifting, pushing, or strenuous upper-body physical exertion",
                "Maintain posture upright while sitting to reduce cartilage tension",
                "Practice relaxed, gentle deep breathing exercises",
                "Avoid activities that provoke sharp chest wall pain"
            ]
        if "headache" in dl or "migraine" in dl:
            return [
                "Retreat to a quiet, completely darkened, cool, and well-ventilated room",
                "Apply an ice pack or cold gel compress wrapped in a cloth over the forehead or temples",
                "Maintain strict regularity in daily sleep and wake schedules",
                "Stay well hydrated with clean water and avoid skipping meals",
                "Practice progressive muscle relaxation and gentle neck stretches"
            ]
        if "fever" in dl or "cold" in dl or "flu" in dl or "dengue" in dl:
            return [
                "Drink 2.5 to 3 liters of fluids (warm water, tender coconut water, clear broths) daily to maintain hydration",
                "Take complete physical bed rest for 2 to 3 days to conserve energy for immune defense",
                "Eat light, easily digestible, warm meals rich in vitamins and minerals",
                "Monitor temperature every 4 to 6 hours and log readings",
                "Wear loose, lightweight cotton clothing and keep the room well-ventilated"
            ]
        return [
            "Maintain optimal daily hydration with water and healthy fluids",
            "Ensure 7-8 hours of sound sleep every night to accelerate recovery",
            "Eat a well-balanced diet rich in fresh vegetables and protein",
            "Avoid strenuous physical strain until symptoms fully improve",
            "Follow up with your physician if symptoms persist beyond 3-5 days"
        ]

    def _build_warnings(self, profile: dict, drug: str, disease: str) -> list:
        warnings = []
        allergies = str(profile.get("allergies", "none")).lower()

        if allergies not in ("none", "", "no allergies", "nil", "n/a"):
            warnings.append(
                f"⚠️ Patient has reported allergies to: {profile.get('allergies')}. "
                f"Verify {drug} is safe before use."
            )

        conditions = str(profile.get("conditions", "none")).lower()
        if conditions not in ("none", "", "no conditions", "nil", "n/a"):
            warnings.append(
                f"⚠️ Pre-existing condition: {profile.get('conditions')}. "
                "Monitor closely during treatment and inform your doctor."
            )

        age = profile.get("age")
        if age is not None:
            try:
                age = int(age)
            except (ValueError, TypeError):
                age = None

        if age is None:
            warnings.append("⚠️ Age not provided: Dosage may need adjustment. Please provide patient age for accurate treatment.")
        elif age < 12:
            warnings.append("⚠️ Pediatric patient: Dosage must be adjusted per body weight. Confirm with a pediatrician before use.")
        elif age > 65:
            warnings.append("⚠️ Elderly patient: Start at lower dosage and monitor for adverse effects, especially kidney and liver function.")

        # Disease-specific warnings
        if "dengue" in disease.lower():
            warnings.append("🚨 CRITICAL: Do NOT take Ibuprofen, Aspirin, or any NSAID — they increase bleeding risk in Dengue.")
        if "diabetes" in disease.lower():
            warnings.append("⚠️ Monitor blood sugar levels daily. Never skip doses or meals without medical advice.")
        if "hypertension" in disease.lower():
            warnings.append("⚠️ Do not stop antihypertensive medication abruptly — this can cause a hypertensive crisis.")

        return warnings if warnings else ["✅ No specific allergy or safety concerns detected. Follow dosage instructions carefully."]

    def _build_treatment_plan(self, disease: str, drug: str, dosage: str, duration: str, lab_tests: dict | None = None) -> list:
        is_immediate = "immediate" in duration.lower()
        step3 = (
            f"3️⃣ Clinical Action & Referral: {duration}. Do not rely solely on home management."
            if is_immediate
            else f"3️⃣ Treatment Schedule & Duration: Maintain exact medication timing for a course of {duration}. If symptoms persist beyond 2–3 days, consult a physician."
        )

        plan = [
            f"1️⃣ Clinical Confirmation & Assessment: Confirm clinical presentation of {disease}.",
            f"2️⃣ Pharmacotherapy Guidance: Recommended regimen: {drug} ({dosage}).",
            step3,
        ]

        if lab_tests and lab_tests.get("required"):
            test_summary = ", ".join(lab_tests.get("tests", [])[:3])
            plan.append(f"4️⃣ Recommended Diagnostic Tests: {test_summary} at a {lab_tests.get('facility', 'nearby hospital or laboratory')}. ({lab_tests.get('urgency', 'Promptly')}).")
            plan.append("5️⃣ Daily Symptom & Vital Tracking: Record symptom changes and temperature twice daily.")
            plan.append("6️⃣ Supportive Care & Lifestyle Protocol: Adhere strictly to hydration, rest, and dietary adjustments.")
            plan.append("7️⃣ Red Flags & Emergency Escalation: Seek immediate emergency medical care if severe pain, high fever (>103°F), breathlessness, or confusion occurs.")
        else:
            plan.append("4️⃣ Daily Symptom & Vital Tracking: Record symptom changes and temperature twice daily.")
            plan.append("5️⃣ Supportive Care & Lifestyle Protocol: Adhere strictly to hydration, rest, and dietary adjustments.")
            plan.append("6️⃣ Red Flags & Emergency Escalation: Seek immediate emergency medical care if severe pain, high fever (>103°F), breathlessness, or confusion occurs.")
            plan.append("7️⃣ Re-evaluation & Physician Consultation: Follow up with a licensed physician if not completely resolved.")

        return plan

