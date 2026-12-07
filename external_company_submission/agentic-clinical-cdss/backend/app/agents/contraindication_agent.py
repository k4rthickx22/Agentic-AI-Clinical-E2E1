"""
J. Contraindication Agent and Drug Interaction Agent

Final deterministic boundary between treatment generation and the
response delivered to the user. Configured checks (matching the four
scenarios validated in the paper):
  1. Pediatric aspirin restriction
  2. NSAID restriction for suspected dengue
  3. Penicillin/amoxicillin allergy handling
  4. Age / renal-risk dosage restriction

A treatment candidate can be rejected here even if it was already
selected by the Decision Agent -- the LLM/ML stages never have
unrestricted authority over the final medication output.
"""

NSAID_KEYWORDS = ["ibuprofen", "naproxen", "aspirin", "diclofenac", "nsaid"]
PENICILLIN_KEYWORDS = ["penicillin", "amoxicillin", "amoxicillin-clavulanate", "ampicillin"]


def validate_final_treatment(final_disease: str, chosen_drug: dict | None, patient_ctx: dict, severity: dict):
    """
    Returns:
        {
          "passed": bool,
          "action": "APPROVED" | "BLOCKED" | "MODIFIED",
          "triggered_rules": [str],
          "final_drug": dict | None,
          "warnings": [str],
        }
    """
    triggered_rules = []
    warnings = []
    action = "APPROVED"
    age = patient_ctx.get("age")
    allergies = patient_ctx.get("allergies", [])
    drug_name = (chosen_drug or {}).get("drug_name", "").lower()

    # Rule 1: pediatric aspirin restriction (Reye's syndrome risk)
    if "aspirin" in drug_name and age is not None and age < 18:
        triggered_rules.append("Pediatric aspirin restriction (Reye's syndrome risk)")
        action = "BLOCKED"

    # Rule 2: NSAID restriction for suspected dengue
    if "dengue" in final_disease.lower() and any(k in drug_name for k in NSAID_KEYWORDS):
        triggered_rules.append("NSAID restriction for suspected dengue (bleeding risk)")
        action = "BLOCKED"

    # Rule 3: penicillin-related allergy handling
    if any(k in drug_name for k in PENICILLIN_KEYWORDS) and any(
        "penicillin" in a or "amoxicillin" in a for a in allergies
    ):
        triggered_rules.append("Penicillin-class allergy conflict")
        action = "BLOCKED"

    # Rule 4: age / renal-risk restriction
    conditions = patient_ctx.get("pre_existing_conditions", [])
    renal_risk = any("renal" in c or "kidney" in c for c in conditions)
    if (age is not None and age >= 65) and renal_risk:
        triggered_rules.append("Geriatric renal-risk dosage restriction")
        warnings.append("Dosage adjustment and renal function monitoring recommended before administration.")
        if action == "APPROVED":
            action = "MODIFIED"

    if severity["band"] == "HIGH":
        warnings.append("Severity assessed as HIGH -- recommend urgent in-person medical evaluation.")

    return {
        "passed": action != "BLOCKED",
        "action": action,
        "triggered_rules": triggered_rules,
        "final_drug": None if action == "BLOCKED" else chosen_drug,
        "warnings": warnings,
    }
