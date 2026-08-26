class TriageTreeAgent:
    """
    TriageTreeAgent evaluates differential diagnoses from the statistical ML model
    against strict clinical decision trees and physiological exclusion rules.
    """

    def screen_diseases(self, profile, disease_probs):
        symptoms = profile.get("structured_symptoms", {})
        filtered = []

        for disease in disease_probs:
            name = disease.get("disease", "")

            # -------------------------------------------------------------
            # 1. Dengue Fever: Requires fever + at least one cardinal sign
            # -------------------------------------------------------------
            if name == "Dengue Fever":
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
            elif name == "Pneumonia":
                has_resp = (
                    symptoms.get("breathing_difficulty")
                    or symptoms.get("chest_pain")
                    or symptoms.get("fever")
                )
                if not (symptoms.get("cough") and has_resp):
                    continue

            # -------------------------------------------------------------
            # 3. Malaria: Requires fever (cyclical/rigors/chills)
            # -------------------------------------------------------------
            elif name == "Malaria":
                if not symptoms.get("fever"):
                    continue

            # -------------------------------------------------------------
            # 4. Typhoid Fever: Requires fever
            # -------------------------------------------------------------
            elif name == "Typhoid Fever":
                if not symptoms.get("fever"):
                    continue

            # -------------------------------------------------------------
            # 5. UTI: Exclude if only upper respiratory symptoms are present
            # -------------------------------------------------------------
            elif name == "UTI":
                if (symptoms.get("cough") or symptoms.get("runny_nose")) and not (
                    symptoms.get("abdominal_pain") or symptoms.get("fever")
                ):
                    continue

            filtered.append(disease)

        # If filtering removed all candidates, preserve original differential list
        if not filtered:
            return disease_probs

        return filtered