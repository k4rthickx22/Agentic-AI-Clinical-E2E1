"""
Interaction Agent (matches Agent #8 in the architecture diagram: "detect
drug-drug interactions"). Separate from the Contraindication Agent, which
checks the recommended drug against the PATIENT (allergies/age/disease).
This agent instead checks the recommended drug against OTHER DRUGS the
patient reports already taking.

Uses a small curated table of well-established, clinically significant
interaction pairs. This is intentionally conservative (few, well-known
pairs) rather than a comprehensive drug-interaction database -- the
prototype flags a short, explicit list rather than fabricating broader
coverage it doesn't have.
"""

# (drug_a_substring, drug_b_substring, severity, description)
KNOWN_INTERACTIONS = [
    ("aspirin", "warfarin", "MAJOR", "Increased bleeding risk when combined with warfarin."),
    ("ibuprofen", "warfarin", "MAJOR", "NSAIDs increase bleeding risk when combined with warfarin."),
    ("nsaid", "warfarin", "MAJOR", "NSAIDs increase bleeding risk when combined with warfarin."),
    ("ibuprofen", "lisinopril", "MODERATE", "NSAIDs can reduce the effectiveness of ACE inhibitors and stress the kidneys."),
    ("ibuprofen", "enalapril", "MODERATE", "NSAIDs can reduce the effectiveness of ACE inhibitors and stress the kidneys."),
    ("aspirin", "ibuprofen", "MODERATE", "Combining NSAIDs increases GI bleeding risk without added benefit."),
    ("metformin", "contrast dye", "MODERATE", "Risk of lactic acidosis; usually paused around contrast imaging."),
    ("sildenafil", "nitrate", "MAJOR", "Combination can cause severe, life-threatening hypotension."),
    ("ciprofloxacin", "theophylline", "MODERATE", "Can raise theophylline levels to toxic range."),
    ("azithromycin", "warfarin", "MODERATE", "Can increase warfarin's blood-thinning effect."),
]


def check_drug_interactions(recommended_drug_name: str, current_medications: list[str]) -> dict:
    """
    Stage: Interaction Agent.
    Returns:
        {
          "checked": bool,          # False if no recommended drug or no reported medications
          "interactions": [{"with": str, "severity": str, "description": str}],
        }
    """
    if not recommended_drug_name or not current_medications:
        return {"checked": False, "interactions": []}

    drug = recommended_drug_name.lower()
    meds = [m.strip().lower() for m in current_medications if m.strip()]

    found = []
    for a, b, severity, desc in KNOWN_INTERACTIONS:
        pair = {a, b}
        if drug not in pair:
            continue
        other = (pair - {drug}).pop() if drug in pair else None
        for med in meds:
            if other and other in med:
                found.append({"with": med, "severity": severity, "description": desc})

    return {"checked": True, "interactions": found}
