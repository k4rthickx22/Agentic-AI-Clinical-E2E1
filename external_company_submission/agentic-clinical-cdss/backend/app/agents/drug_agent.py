"""
F. Drug Agent (drug candidate retrieval)
G. Risk Agent (patient-specific drug-risk assessment)
"""
from app.data_loader import drugs_for_disease


def retrieve_drug_candidates(final_disease: str):
    """Stage 6: pull all drug-safety records matching the diagnosed condition."""
    return drugs_for_disease(final_disease)


def _safe_int(v, default=None):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def assess_patient_risk(candidates: list, age=None, allergies=None, conditions=None):
    """
    Stage 7: Risk Agent.
    Filters/annotates each drug candidate against age range, allergy
    list, and comorbidities (renal/hepatic risk keywords in the
    pre-existing conditions list).
    """
    allergies = allergies or []
    conditions = [c.lower() for c in (conditions or [])]
    renal_risk = any("renal" in c or "kidney" in c for c in conditions)
    hepatic_risk = any("hepatic" in c or "liver" in c for c in conditions)

    assessed = []
    for drug in candidates:
        flags = []
        min_age = _safe_int(drug.get("min_age"))
        max_age = _safe_int(drug.get("max_age"))

        age_ok = True
        if age is not None:
            if min_age is not None and age < min_age:
                age_ok = False
                flags.append(f"Below minimum age ({min_age}+)")
            if max_age is not None and age > max_age:
                age_ok = False
                flags.append(f"Above maximum age ({max_age})")

        allergy_field = (drug.get("allergy") or "").strip().lower()
        allergy_conflict = allergy_field not in ("", "none") and any(
            allergy_field in a or a in allergy_field for a in allergies
        )
        if allergy_conflict:
            flags.append(f"Patient-reported allergy conflict: {allergy_field}")

        if renal_risk and "renal" in (drug.get("cause_keywords", "") + drug.get("mechanism_of_action", "")).lower():
            flags.append("Renal risk comorbidity present -- dosage review required")
        if hepatic_risk:
            flags.append("Hepatic risk comorbidity present -- dosage review required") if "hepat" in (
                drug.get("mechanism_of_action", "") or ""
            ).lower() else None

        assessed.append(
            {
                **drug,
                "age_eligible": age_ok,
                "allergy_conflict": allergy_conflict,
                "risk_flags": flags,
                "eligible": age_ok and not allergy_conflict,
            }
        )

    return assessed
