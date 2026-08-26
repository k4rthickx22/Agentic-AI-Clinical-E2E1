class SafetyAgent:
    """
    SafetyAgent enforces clinical prevalence guardrails to prevent over-diagnosis
    of severe or rare conditions when only non-specific, isolated symptoms are present.
    """

    def _matches(self, disease_name: str, targets: tuple) -> bool:
        dn = str(disease_name).lower().strip()
        return any(t.lower() in dn or dn in t.lower() for t in targets)

    def filter_diagnosis(self, profile, diagnosis):
        symptoms = profile.get("structured_symptoms", {})
        disease = diagnosis.get("disease", "")

        # 1. Dengue Fever - requires cardinal signs (rash, bleeding, joint pain, or severe myalgia)
        if self._matches(disease, ("dengue", "dengue fever")):
            if not (
                symptoms.get("rash")
                or symptoms.get("bleeding")
                or symptoms.get("joint_pain")
                or symptoms.get("retro_orbital_pain")
            ):
                diagnosis["disease"] = "Normal Fever"
                diagnosis["flag"] = "downgraded_safety_rule"

        # 2. Malaria - requires chills/rigors or cyclical pattern with fever
        elif self._matches(disease, ("malaria", "plasmodium")):
            if not (
                symptoms.get("fever")
                and (symptoms.get("chills") or symptoms.get("sweating") or symptoms.get("fatigue"))
            ):
                diagnosis["disease"] = "Normal Fever"
                diagnosis["flag"] = "downgraded_safety_rule"

        # 3. Typhoid Fever - requires continuous fever or GI involvement
        elif self._matches(disease, ("typhoid", "typhoid fever", "enteric fever")):
            if not (
                symptoms.get("fever")
                and (symptoms.get("abdominal_pain") or symptoms.get("headache") or symptoms.get("fatigue"))
            ):
                diagnosis["disease"] = "Normal Fever"
                diagnosis["flag"] = "downgraded_safety_rule"

        # 4. Pneumonia - requires lower respiratory involvement
        elif self._matches(disease, ("pneumonia", "bronchopneumonia")):
            has_cough = symptoms.get("cough")
            has_resp = (
                symptoms.get("breathing_difficulty")
                or symptoms.get("chest_pain")
                or symptoms.get("high_fever")
            )
            if not (has_cough and has_resp):
                diagnosis["disease"] = "Bronchitis" if has_cough else "Common Cold"
                diagnosis["flag"] = "downgraded_safety_rule"

        # 5. Viral Fever - if isolated fever without systemic/URTI symptoms, simplify to Normal Fever
        elif self._matches(disease, ("viral fever", "acute viral fever")):
            specific_symptoms = [
                symptoms.get("cough"), symptoms.get("sore_throat"),
                symptoms.get("runny_nose"), symptoms.get("vomiting"),
                symptoms.get("headache"), symptoms.get("fatigue"),
                symptoms.get("body_pain"), symptoms.get("joint_pain")
            ]
            if not any(specific_symptoms):
                diagnosis["disease"] = "Normal Fever"
                diagnosis["flag"] = "simplified_safety_rule"

        return diagnosis
