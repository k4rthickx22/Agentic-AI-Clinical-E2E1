class TriageTreeAgent:
    """
    TriageTreeAgent evaluates differential diagnoses from the statistical ML model
    against strict clinical decision trees and physiological exclusion rules.
    """

    def screen_diseases(self, profile, disease_probs):
        symptoms = profile.get("structured_symptoms", {})
        filtered = []

        for disease in disease_probs:
            name = str(disease.get("disease", "")).strip()

            # -------------------------------------------------------------
            # 1. Dengue Fever: Requires fever + at least one cardinal sign
            # -------------------------------------------------------------
            if "dengue" in name.lower():
                has_cardinal = (
                    symptoms.get("rash")
                    or symptoms.get("joint_pain")
                    or symptoms.get("bleeding")
                    or symptoms.get("retro_orbital_pain")
                )
                if not (symptoms.get("fever") and has_cardinal):
                    continue

            # -------------------------------------------------------------
            # 2. Pneumonia: Requires cough + lower respiratory / pleuritic sign
            # -------------------------------------------------------------
            elif "pneumonia" in name.lower():
                has_resp = (
                    symptoms.get("breathing_difficulty")
                    or symptoms.get("chest_pain")
                    or symptoms.get("fever")
                )
                if not (symptoms.get("cough") and has_resp):
                    continue

            # -------------------------------------------------------------
            # 3. Malaria: Requires fever + rigors/chills/sweating
            # -------------------------------------------------------------
            elif "malaria" in name.lower():
                has_malaria_sign = (
                    symptoms.get("chills")
                    or symptoms.get("rigors")
                    or symptoms.get("high_fever")
                    or "chill" in str(profile.get("raw_symptoms", "")).lower()
                    or "rigor" in str(profile.get("raw_symptoms", "")).lower()
                )
                if not (symptoms.get("fever") and has_malaria_sign):
                    continue

            # -------------------------------------------------------------
            # 4. Typhoid Fever: Requires fever + step-ladder/prolonged/abdominal signs
            # -------------------------------------------------------------
            elif "typhoid" in name.lower():
                has_typhoid_sign = (
                    symptoms.get("abdominal_pain")
                    or symptoms.get("step_ladder_fever")
                    or symptoms.get("prolonged_fever")
                    or "prolonged" in str(profile.get("raw_symptoms", "")).lower()
                    or "constipation" in str(profile.get("raw_symptoms", "")).lower()
                )
                if not (symptoms.get("fever") and has_typhoid_sign):
                    continue

            # -------------------------------------------------------------
            # 5. UTI: Exclude if only upper respiratory symptoms are present
            # -------------------------------------------------------------
            elif "uti" in name.lower() or "urinary" in name.lower():
                if (symptoms.get("cough") or symptoms.get("runny_nose")) and not (
                    symptoms.get("abdominal_pain") or symptoms.get("fever") or symptoms.get("dysuria")
                ):
                    continue

            # -------------------------------------------------------------
            # 6. Sinusitis: Requires nasal / facial signs if headache is present
            # -------------------------------------------------------------
            elif "sinus" in name.lower():
                has_sinus_sign = (
                    symptoms.get("runny_nose")
                    or symptoms.get("nasal_congestion")
                    or symptoms.get("facial_pressure")
                    or any(w in str(profile.get("symptoms", "")).lower() for w in ["nasal", "sinus", "cheek", "face", "runny", "mucus", "post nasal"])
                )
                if not has_sinus_sign and symptoms.get("headache"):
                    continue

            filtered.append(disease)

        # If filtering removed all candidates, fall back to safe homecare differentials
        if not filtered:
            return [{"disease": "Viral Fever", "probability": 0.65}, {"disease": "Normal Fever", "probability": 0.35}] if symptoms.get("fever") else disease_probs

        return filtered