class DiagnosisSupervisor:
    """
    Validates and annotates the primary clinical diagnosis from ClinicalJudge
    and differential candidates with clinical confidence flags.

    Flag semantics (per clinical convention):
      - "confirmed_pattern": Confirmed by explicit lab/imaging in patient data
      - "likely"           : High multi-signal clinical consensus
      - "suspected"        : Serious infections (Dengue, Malaria, Typhoid, Pneumonia)
                             requiring definitive lab confirmation
      - "possible"         : Standard clinical differential candidate
    """

    HIGH_RISK_DISEASES = {
        "Dengue Fever",
        "Malaria",
        "Typhoid Fever",
        "Pneumonia",
        "Sepsis",
        "Meningitis",
    }
    HIGH_RISK_THRESHOLD = 0.85

    def select_primary(self, disease_probs, established_primary=None):
        if established_primary and isinstance(established_primary, dict) and established_primary.get("disease"):
            primary = dict(established_primary)
        elif established_primary and isinstance(established_primary, str):
            primary = {"disease": established_primary, "probability": 0.50}
        else:
            # Sort by descending probability
            ranked = sorted(
                disease_probs,
                key=lambda x: x.get("probability", 0.0),
                reverse=True,
            )
            primary = dict(ranked[0]) if ranked else {"disease": "Unknown", "probability": 0.0}

        disease_name = primary.get("disease", "")
        prob = primary.get("probability", 0.0)

        # Preserve existing flag if already assigned by ClinicalJudge (e.g. confirmed_pattern or suspected)
        existing_flag = primary.get("flag")

        if disease_name in self.HIGH_RISK_DISEASES:
            if existing_flag == "confirmed_pattern":
                primary["flag"] = "confirmed_pattern"
            elif prob >= self.HIGH_RISK_THRESHOLD:
                primary["flag"] = "suspected_high_confidence"
            else:
                primary["flag"] = "suspected"
            primary["flag_note"] = (
                f"Lab confirmation required before treating for {disease_name}. "
                "Do not initiate targeted therapy on clinical suspicion alone."
            )
        elif existing_flag:
            primary["flag"] = existing_flag
        elif prob >= 0.80:
            primary["flag"] = "likely"
        else:
            primary["flag"] = "possible"

        return primary