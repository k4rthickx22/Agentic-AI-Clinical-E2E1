"""
DrugInteractionAgent — Phase 5 Deterministic Drug-Drug & Drug-Condition Interaction Engine.

Classifies interaction severities:
- CONTRAINDICATED (hazardous combination strictly blocked)
- MAJOR (high clinical risk requiring immediate modification or specialist monitoring)
- MODERATE (manageable interaction requiring dose timing or glucose/vital monitoring)
- MINOR (mild interaction)
- NONE (no known interaction in verified database)
- UNKNOWN (interaction data unavailable / incomplete medication history)
"""

from typing import Dict, Any, List, Optional, Tuple


class DrugInteractionAgent:
    """Deterministic clinical drug-drug and drug-condition interaction checker."""

    # Interaction knowledge base with explicit severity tiers
    DRUG_DRUG_RULES: List[Dict[str, Any]] = [
        {
            "drug1": "maoi",
            "drug2": "ssri",
            "severity": "CONTRAINDICATED",
            "warning": "🚫 MAOI + SSRI: Fatal Serotonin Syndrome risk — ABSOLUTE contraindication. Minimum 14-day washout period required."
        },
        {
            "drug1": "maoi",
            "drug2": "sertraline",
            "severity": "CONTRAINDICATED",
            "warning": "🚫 MAOI + Sertraline: Fatal Serotonin Syndrome risk — ABSOLUTE contraindication."
        },
        {
            "drug1": "warfarin",
            "drug2": "aspirin",
            "severity": "MAJOR",
            "warning": "⚠️ Warfarin + Aspirin: Major gastrointestinal & systemic bleeding risk — requires strict INR monitoring."
        },
        {
            "drug1": "warfarin",
            "drug2": "ibuprofen",
            "severity": "MAJOR",
            "warning": "⚠️ Warfarin + Ibuprofen (NSAID): Synergistic bleeding risk and platelet inhibition — avoid combination."
        },
        {
            "drug1": "ssri",
            "drug2": "tramadol",
            "severity": "MAJOR",
            "warning": "⚠️ SSRI + Tramadol: Risk of Serotonin Syndrome & lowered seizure threshold — use alternative non-serotonergic analgesic."
        },
        {
            "drug1": "methotrexate",
            "drug2": "nsaid",
            "severity": "MAJOR",
            "warning": "⚠️ Methotrexate + NSAIDs: NSAIDs reduce renal methotrexate clearance — risk of severe bone marrow toxicity."
        },
        {
            "drug1": "methotrexate",
            "drug2": "ibuprofen",
            "severity": "MAJOR",
            "warning": "⚠️ Methotrexate + Ibuprofen: Risk of severe methotrexate toxicity — alternative pain therapy required."
        },
        {
            "drug1": "lithium",
            "drug2": "ibuprofen",
            "severity": "MAJOR",
            "warning": "⚠️ Lithium + Ibuprofen/NSAIDs: NSAIDs significantly elevate serum lithium levels — risk of lithium toxicity."
        },
        {
            "drug1": "lithium",
            "drug2": "naproxen",
            "severity": "MAJOR",
            "warning": "⚠️ Lithium + Naproxen: Risk of lithium toxicity — frequent serum lithium monitoring required."
        },
        {
            "drug1": "digoxin",
            "drug2": "amiodarone",
            "severity": "MAJOR",
            "warning": "⚠️ Digoxin + Amiodarone: Amiodarone doubles digoxin serum concentration — reduce digoxin dose by 50%."
        },
        {
            "drug1": "azithromycin",
            "drug2": "amiodarone",
            "severity": "MAJOR",
            "warning": "⚠️ Azithromycin + Amiodarone: Additive QT prolongation risk — potential for fatal Torsades de Pointes arrhythmia."
        },
        {
            "drug1": "ciprofloxacin",
            "drug2": "antacid",
            "severity": "MODERATE",
            "warning": "ℹ️ Ciprofloxacin + Antacids (Magnesium/Aluminum): Chelation impairs antibiotic absorption — separate doses by at least 2 hours."
        },
        {
            "drug1": "metformin",
            "drug2": "contrast",
            "severity": "MODERATE",
            "warning": "ℹ️ Metformin + Iodinated Radiocontrast: Withhold Metformin 48h before/after contrast procedure — risk of lactic acidosis."
        }
    ]

    DRUG_CONDITION_RULES: List[Dict[str, Any]] = [
        {
            "drug": "ibuprofen",
            "condition": "kidney",
            "severity": "MAJOR",
            "warning": "⚠️ Ibuprofen (NSAID) + Renal Disease: Inhibits renal prostaglandins, worsening renal perfusion and acute kidney injury."
        },
        {
            "drug": "naproxen",
            "condition": "kidney",
            "severity": "MAJOR",
            "warning": "⚠️ Naproxen (NSAID) + Renal Disease: Risk of acute renal failure — use Paracetamol instead."
        },
        {
            "drug": "ibuprofen",
            "condition": "pregnant",
            "severity": "CONTRAINDICATED",
            "warning": "🚫 Ibuprofen + 3rd Trimester Pregnancy: Strictly contraindicated — causes premature closure of fetal ductus arteriosus."
        },
        {
            "drug": "doxycycline",
            "condition": "pregnant",
            "severity": "CONTRAINDICATED",
            "warning": "🚫 Doxycycline + Pregnancy: Strictly contraindicated — causes permanent fetal tooth discoloration and bone growth inhibition."
        },
        {
            "drug": "ciprofloxacin",
            "condition": "diabetes",
            "severity": "MODERATE",
            "warning": "ℹ️ Ciprofloxacin + Diabetes: Fluoroquinolones may cause severe hypoglycemia or dysglycemia — monitor blood glucose."
        },
        {
            "drug": "prednisolone",
            "condition": "diabetes",
            "severity": "MODERATE",
            "warning": "ℹ️ Systemic Corticosteroids + Diabetes: Steroids significantly increase insulin resistance and blood glucose."
        },
        {
            "drug": "paracetamol",
            "condition": "liver",
            "severity": "MODERATE",
            "warning": "ℹ️ Paracetamol + Liver Disease: Cap daily dose at 2g/day; contraindicated in acute liver failure."
        }
    ]

    def check_interactions(self, final_decision: dict, patient_profile: dict) -> list:
        """Backward-compatible helper returning list of warning strings."""
        res = self.evaluate_interactions(final_decision, patient_profile)
        return res["warning_messages"]

    def evaluate_interactions(
        self,
        final_decision: Dict[str, Any],
        patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Evaluates full multi-drug and drug-condition interactions and assigns highest severity tier.
        """
        drug_str = str(final_decision.get("recommended_drug", "")).lower()
        conditions_str = str(patient_profile.get("conditions", "")).lower()
        allergies_str = str(patient_profile.get("allergies", "")).lower()
        
        # Current medications can be in patient profile
        current_meds = str(patient_profile.get("current_medications", "")).lower()
        context = f"{conditions_str} {allergies_str} {current_meds}".strip()

        detected_interactions: List[Dict[str, Any]] = []
        warning_messages: List[str] = []
        highest_severity = "NONE"

        SEVERITY_ORDER = {
            "CONTRAINDICATED": 4,
            "MAJOR": 3,
            "MODERATE": 2,
            "MINOR": 1,
            "NONE": 0,
            "UNKNOWN": 0
        }

        # 1. Check Drug-Drug Interactions
        for rule in self.DRUG_DRUG_RULES:
            d1 = rule["drug1"]
            d2 = rule["drug2"]
            # Trigger if one drug in target medication and other drug in patient context/meds
            if (d1 in drug_str and d2 in context) or (d2 in drug_str and d1 in context):
                detected_interactions.append(rule)
                warning_messages.append(rule["warning"])
                if SEVERITY_ORDER.get(rule["severity"], 0) > SEVERITY_ORDER.get(highest_severity, 0):
                    highest_severity = rule["severity"]

        # 2. Check Drug-Condition Interactions
        for rule in self.DRUG_CONDITION_RULES:
            d = rule["drug"]
            c = rule["condition"]
            if d in drug_str and c in context:
                detected_interactions.append(rule)
                warning_messages.append(rule["warning"])
                if SEVERITY_ORDER.get(rule["severity"], 0) > SEVERITY_ORDER.get(highest_severity, 0):
                    highest_severity = rule["severity"]

        is_blocked = highest_severity == "CONTRAINDICATED"
        requires_clinician = highest_severity in ("MAJOR", "MODERATE")

        return {
            "highest_severity": highest_severity,
            "interactions": detected_interactions,
            "warning_messages": warning_messages,
            "is_blocked": is_blocked,
            "requires_clinician": requires_clinician,
            "interaction_status": "INTERACTIONS_DETECTED" if detected_interactions else ("NO_KNOWN_INTERACTION" if context else "INTERACTION_DATA_UNAVAILABLE")
        }
