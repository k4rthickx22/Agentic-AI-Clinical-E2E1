class SeverityAgent:

    def detect_severity(self, patient_profile):
        structured = patient_profile["structured_symptoms"]
        predicted_disease = patient_profile["predicted_disease"]
        probabilities = patient_profile["disease_probabilities"]
        age = patient_profile["age"]
        conditions = str(patient_profile.get("conditions", "")).lower()
        symptoms_text = str(patient_profile.get("symptoms", "")).lower()

        # Base score for active clinical presentation (never 0 when symptoms exist)
        emergency_score = 15
        reasons = ["Active clinical symptom presentation evaluated"]

        # ----------------------------------
        # 1️⃣ Symptom Intensity Modifiers
        # ----------------------------------
        if structured.get("severity") == "severe":
            emergency_score += 25
            reasons.append("High symptom intensity reported (severe/crushing/unbearable)")
        elif structured.get("severity") == "moderate":
            emergency_score += 15
            reasons.append("Moderate symptom intensity reported (increasing/more pain)")

        # ----------------------------------
        # 2️⃣ Specific Clinical Signals
        # ----------------------------------
        # Chest pain detection (including localized/left chest pain)
        if structured.get("chest_pain") or any(kw in symptoms_text for kw in ("chest", "rib pain", "costochondritis", "நெஞ்சு", "छाती")):
            emergency_score += 35
            reasons.append("Chest discomfort/chest wall pain detected — cardiac/musculoskeletal evaluation required")

        if structured.get("breathing_difficulty"):
            emergency_score += 30
            reasons.append("Breathing difficulty/dyspnea detected")

        if structured.get("bleeding"):
            emergency_score += 40
            reasons.append("Active bleeding symptom detected")

        if structured.get("confusion"):
            emergency_score += 40
            reasons.append("⚠️ Altered consciousness/confusion detected — neurological risk factor")

        if structured.get("vomiting") and structured.get("severity") == "severe":
            emergency_score += 15
            reasons.append("Severe persistent vomiting")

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

        top_prob = probabilities[0]["probability"] if probabilities else 0.8
        if top_prob > 0.80:
            emergency_score += 10
            reasons.append("High confidence clinical diagnosis match")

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
        if age >= 65 or age <= 5:
            emergency_score += 15
            reasons.append("Age-related clinical risk factor (<5 or >=65 years)")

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