class SeverityAgent:

    def detect_severity(self, patient_profile):
        structured = patient_profile.get("structured_symptoms", {})
        predicted_disease = patient_profile.get("predicted_disease", "Unknown")
        probabilities = patient_profile.get("disease_probabilities", [])
        age = patient_profile.get("age")
        conditions = str(patient_profile.get("conditions", "")).lower()
        symptoms_text = str(patient_profile.get("symptoms", "")).lower()

        # Base score for active clinical presentation (never 0 when symptoms exist)
        emergency_score = 15
        reasons = ["Active clinical symptom presentation evaluated"]

        # ----------------------------------
        # 1️⃣ Symptom Intensity Modifiers
        # ----------------------------------
        if structured.get("severity") == "severe" or any(kw in symptoms_text for kw in ("severe", "unbearable", "excruciating", "violent", "crushing", "extreme")):
            emergency_score += 35
            reasons.append("High symptom intensity reported (severe/crushing/unbearable)")
        elif structured.get("severity") == "moderate" or any(kw in symptoms_text for kw in ("moderate", "worsening", "increasing", "persistent")):
            emergency_score += 20
            reasons.append("Moderate symptom intensity reported (increasing/persistent)")

        # ----------------------------------
        # 2️⃣ Specific Clinical Signals & Home Measurements
        # ----------------------------------
        measurements = structured.get("home_measurements", {})

        # Severe coughing / chronic cough
        if (structured.get("cough") and structured.get("severity") == "severe") or any(kw in symptoms_text for kw in ("severe cough", "severe coughing", "unbearable cough", "paroxysmal cough", "coughing fits", "cough for 3 weeks", "more than 3 weeks")):
            emergency_score += 25
            reasons.append("Severe persistent/paroxysmal coughing detected — potential lower respiratory compromise requiring clinical evaluation")

        # Low SpO2 Hypoxia check (<93%) or severe acute gasping
        if measurements.get("spo2_percent") and measurements["spo2_percent"] < 93:
            emergency_score += 50
            reasons.append(f"🚨 Critical Hypoxia: SpO2 reading {measurements['spo2_percent']}% indicates acute respiratory compromise")
        elif any(kw in symptoms_text for kw in ("gasping", "cannot speak", "cannot breathe", "suffocating", "breathless at rest")):
            emergency_score += 45
            reasons.append("🚨 Severe acute respiratory compromise / gasping detected")
        elif structured.get("breathing_difficulty"):
            emergency_score += 30
            reasons.append("Breathing difficulty/dyspnea detected")


        # Hypertensive crisis (BP >180/110)
        if (measurements.get("bp_systolic") and measurements["bp_systolic"] >= 180) or (measurements.get("bp_diastolic") and measurements["bp_diastolic"] >= 110):
            emergency_score += 50
            reasons.append(f"🚨 Hypertensive Crisis: Blood pressure {measurements.get('bp_systolic')}/{measurements.get('bp_diastolic')} mmHg requires emergency clinical evaluation")

        # Hyperpyrexia (>39.5 C or >103 F)
        if (measurements.get("temperature_c") and measurements["temperature_c"] >= 39.5) or (measurements.get("temperature_f") and measurements["temperature_f"] >= 103.0):
            emergency_score += 30
            reasons.append("High-grade fever / hyperpyrexia detected")

        # Severe Neurological & Thunderclap Headache
        if any(kw in symptoms_text for kw in ("worst headache", "thunderclap", "neck stiffness", "stiff neck with headache", "slurred speech", "drooping", "weakness on one side")):
            emergency_score += 45
            reasons.append("🚨 Acute neurological emergency signal (thunderclap headache, meningismus, or stroke sign)")

        # Chest pain detection — use specific clinical phrases to avoid false positives
        # NOTE: bare 'chest' is too broad and causes score inflation
        CHEST_PAIN_PHRASES = (
            "chest pain", "chest tightness", "chest pressure", "chest discomfort",
            "rib pain", "costochondritis", "pain in my chest", "pain in chest",
            "left chest", "chest ache", "heart pain", "sternum pain",
            "crushing tightness", "\u0ba8\u0bc6\u0b9e\u0bcd\u0b9a\u0bc1",  # Tamil: chest
            "\u091b\u093e\u0924\u0940"   # Hindi: chest
        )
        is_chest_negated = "chest_pain" in structured.get("negative_symptoms", [])
        if structured.get("chest_pain") or (not is_chest_negated and any(kw in symptoms_text for kw in CHEST_PAIN_PHRASES)):
            emergency_score += 35
            reasons.append("Chest discomfort/chest wall pain detected — cardiac/musculoskeletal evaluation required")

        if structured.get("bleeding") or any(kw in symptoms_text for kw in ("blood in vomit", "vomiting blood", "dark blood", "black stool", "melena", "bloody stool", "black tarry", "tarry stool", "vomiting significant amounts of dark blood")):
            emergency_score += 45
            reasons.append("🚨 Active bleeding / GI hemorrhage detected")

        # Anaphylaxis / Acute airway compromise
        if any(kw in symptoms_text for kw in ("lip and tongue", "swelling of lip", "tongue swelling", "throat closing", "anaphylaxis", "bee sting")):
            emergency_score += 50
            reasons.append("🚨 Acute allergic airway compromise / suspected anaphylaxis — Immediate Emergency Evaluation Required")

        # Cauda Equina Syndrome Red Flag (back pain + bladder/bowel incontinence or perineal/groin numbness)
        if any(kw in symptoms_text for kw in ("bladder bowel", "bowel control", "bladder control", "loss of bladder", "loss of bowel", "saddle anesthesia", "groin numbness", "numbness in groin")):
            emergency_score += 50
            reasons.append("🚨 Acute Cauda Equina Syndrome signal (back pain with loss of bladder/bowel control or saddle anesthesia) — Emergency Surgical Evaluation Required")


        if structured.get("confusion"):
            emergency_score += 40
            reasons.append("⚠️ Altered consciousness/confusion detected — neurological risk factor")

        if structured.get("vomiting"):
            emergency_score += 10
            reasons.append("Active vomiting reported — hydration and electrolyte monitoring advised")

        if structured.get("rash"):
            emergency_score += 10
            reasons.append("Skin rash detected — allergic or infectious etiology")

        if structured.get("joint_pain") and structured.get("fever"):
            emergency_score += 15
            reasons.append("Fever with joint pain — high risk viral infection (Dengue/Chikungunya)")

        if structured.get("dizziness"):
            emergency_score += 10
            reasons.append("Dizziness reported — cardiovascular/dehydration check advised")

        if structured.get("diarrhea") and structured.get("fever"):
            emergency_score += 10
            reasons.append("Fever with diarrhea — enteric infection risk")

        if structured.get("abdominal_pain") and structured.get("vomiting"):
            emergency_score += 15
            reasons.append("Abdominal pain with vomiting — acute GI risk")

        # ----------------------------------
        # 3️⃣ Duration & Disease Risk
        # ----------------------------------
        if structured.get("duration_days") and structured["duration_days"] >= 5:
            emergency_score += 10
            reasons.append("Symptoms persisting for >5 days")

        high_risk_diseases = [
            "Pneumonia", "Dengue Fever", "Asthma", "Sepsis", "Costochondritis", "Musculoskeletal Chest Pain", "Typhoid Fever"
        ]
        for disease_info in (probabilities[:5] if probabilities else []):
            disease = disease_info.get("disease", "")
            if any(hr.lower() in disease.lower() for hr in high_risk_diseases):
                emergency_score += 10
                reasons.append(f"Clinical risk factor associated with: {disease}")
                break

        # ----------------------------------
        # 4️⃣ Age & Comorbidity Risk
        # ----------------------------------
        if age is not None:
            try:
                numeric_age = int(age)
                if numeric_age >= 65 or numeric_age <= 5:
                    emergency_score += 15
                    reasons.append("Age-related clinical risk factor (<5 or >=65 years)")
            except (ValueError, TypeError):
                pass

        high_risk_conditions = ["diabetes", "hypertension", "heart disease", "kidney disease", "asthma", "copd"]
        for condition in high_risk_conditions:
            if condition in conditions:
                emergency_score += 10
                reasons.append(f"Pre-existing comorbidity: {condition}")

        # Final Score Capping
        final_score = min(emergency_score, 95)

        # ----------------------------------
        # FINAL TRIAGE DECISION
        # ----------------------------------
        if final_score >= 60:
            return {
                "level": "HIGH",
                "recommendation": "🚨 Immediate medical evaluation / hospital visit recommended.",
                "score": final_score,
                "reasons": reasons
            }
        elif final_score >= 35:
            return {
                "level": "MODERATE",
                "recommendation": "⚠️ Medical consultation advised within 24 hours.",
                "score": final_score,
                "reasons": reasons
            }
        else:
            return {
                "level": "LOW",
                "recommendation": "✅ Home care possible with close symptom monitoring.",
                "score": final_score,
                "reasons": reasons
            }