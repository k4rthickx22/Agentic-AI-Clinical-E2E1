"""
H. Decision Agent (treatment decision generation)
"""
from app.data_loader import treatment_for_disease


def generate_treatment_decision(final_disease: str, risk_assessed_drugs: list):
    """
    Stage 8. Combines the structured treatment repository entry with the
    subset of drug candidates that passed the Risk Agent's eligibility
    check. If the repository's primary drug was rejected, an eligible
    alternative from the same disease's drug list is substituted. If no
    eligible alternative exists, the dosage is left blank rather than
    silently falling back to the rejected drug's dosage text -- showing
    a rejected drug's dosage next to "no eligible drug" would be
    contradictory and misleading.
    """
    repo_entry = treatment_for_disease(final_disease)
    eligible = [d for d in risk_assessed_drugs if d["eligible"]]
    rejected = [d for d in risk_assessed_drugs if not d["eligible"]]

    chosen_drug = None
    substitution_note = None

    if repo_entry:
        primary_name = repo_entry.get("drug", "")
        primary_match = next(
            (d for d in risk_assessed_drugs if d.get("drug_name", "").lower() in primary_name.lower()
             or primary_name.lower() in d.get("drug_name", "").lower()),
            None,
        )
        if primary_match and primary_match["eligible"]:
            chosen_drug = primary_match
        elif primary_match and not primary_match["eligible"]:
            # try the alternative_drug field, or any other eligible candidate
            alt_name = (primary_match.get("alternative_drug") or "").lower()
            alt_match = next((d for d in eligible if alt_name and alt_name in d.get("drug_name", "").lower()), None)
            chosen_drug = alt_match or (eligible[0] if eligible else None)
            if chosen_drug:
                substitution_note = (
                    f"Repository primary drug '{primary_name}' rejected "
                    f"({', '.join(primary_match['risk_flags'])}); substituted alternative."
                )
            else:
                substitution_note = (
                    f"Repository primary drug '{primary_name}' rejected "
                    f"({', '.join(primary_match['risk_flags'])}); no eligible alternative found in the "
                    "drug database for this patient. Clinician consultation required for medication and dosing."
                )
        elif eligible:
            chosen_drug = eligible[0]
    elif eligible:
        chosen_drug = eligible[0]

    return {
        "repository_entry": repo_entry,
        "chosen_drug": chosen_drug,
        "eligible_alternatives": eligible,
        "rejected_candidates": rejected,
        "substitution_note": substitution_note,
        # Only ever the CHOSEN drug's dosage -- never falls back to the
        # repository's default dosage text when no drug was approved,
        # since that text would describe a drug this patient can't take.
        "dosage": chosen_drug.get("dosage") if chosen_drug else None,
        "lifestyle": (repo_entry or {}).get("lifestyle", []),
        "when_to_seek_care": (repo_entry or {}).get("when_to_seek_care"),
        "guideline_citation": (repo_entry or {}).get("guideline_citation"),
        "icd10_code": (repo_entry or {}).get("icd10_code"),
    }
