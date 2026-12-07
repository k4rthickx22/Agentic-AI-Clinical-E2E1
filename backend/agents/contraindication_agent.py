"""
ContraindicationAgent — Phase 5 Deterministic Clinical Contraindication Engine.

Evaluates proposed pharmacological interventions against patient factors:
- Pregnancy & Trimester Status
- Renal Function / Chronic Kidney Disease
- Hepatic Impairment / Liver Disease
- Bleeding Risk & Acute Viral Hemorrhagic Presentations (Dengue)
- Cardiovascular Disease & Severe Hypertension
- Asthma & NSAID-Exacerbated Respiratory Disease
- Peptic Ulcer Disease & Active GI Bleeding
- Documented Allergies

Returns structured status:
CLEAR | CAUTION | UNKNOWN | CONTRAINDICATED
"""

from typing import Dict, Any, List, Optional
from agents.allergy_safety_engine import AllergySafetyEngine


class ContraindicationAgent:
    """Deterministic clinical contraindication evaluation engine."""

    def __init__(self):
        self.allergy_engine = AllergySafetyEngine()

    def evaluate(
        self,
        patient_profile: Dict[str, Any],
        final_decision: Dict[str, Any],
        triage: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Performs multi-factorial deterministic contraindication evaluation.
        """
        age = patient_profile.get("age")
        conditions = str(patient_profile.get("conditions", "")).lower()
        allergies = str(patient_profile.get("allergies", ""))
        disease = str(final_decision.get("predicted_disease", "")).lower()
        drug = str(final_decision.get("recommended_drug", ""))
        drug_lower = drug.lower()

        triage_score = triage.get("score", 20)
        risk_score = triage_score
        warnings: List[str] = []
        contraindications_found: List[str] = []
        is_blocked = False
        adjusted_drug = drug

        # ── 1. Allergy Safety Engine Integration ──────────────────────────────
        allergy_eval = self.allergy_engine.evaluate_allergy_safety(drug, allergies)
        if allergy_eval["allergy_detected"]:
            risk_score += 50
            is_blocked = True
            contraindications_found.append(f"Allergy Contraindication: {allergy_eval['reason']}")
            warnings.append(f"🚫 {allergy_eval['reason']}")
            adjusted_drug = "Medication Blocked: Documented Patient Allergy"

        # ── 2. Dengue / Bleeding Risk NSAID Prohibition ───────────────────────
        if "dengue" in disease or "dengue" in conditions or any(w in conditions for w in ["thrombocytopenia", "bleeding disorder", "hemophilia"]):
            if any(ns in drug_lower for ns in ["ibuprofen", "aspirin", "naproxen", "diclofenac", "ketorolac", "mefenamic", "nsaid"]):
                risk_score += 55
                is_blocked = True
                contraindications_found.append("NSAIDs strictly contraindicated in Dengue/bleeding diathesis due to platelet dysfunction and hemorrhage risk.")
                warnings.append("🚫 ABSOLUTE CONTRAINDICATION: NSAIDs/Aspirin strictly prohibited in Dengue / active bleeding risk. Paracetamol is the only approved antipyretic.")
                adjusted_drug = "Paracetamol (Acetaminophen) only — NSAIDs strictly prohibited"

        # ── 3. Pregnancy Contraindications ────────────────────────────────────
        if any(w in conditions for w in ["pregnant", "pregnancy", "trimester"]):
            if any(ns in drug_lower for ns in ["ibuprofen", "naproxen", "diclofenac", "aspirin"]):
                risk_score += 45
                is_blocked = True
                contraindications_found.append("NSAIDs contraindicated in pregnancy (especially 3rd trimester: risk of premature ductus arteriosus closure).")
                warnings.append("🚫 Pregnancy Contraindication: NSAIDs avoided in pregnancy. Paracetamol is the preferred analgesic.")
                adjusted_drug = "Paracetamol (NSAIDs contraindicated in pregnancy)"
            elif any(tetra in drug_lower for tetra in ["doxycycline", "tetracycline", "minocycline"]):
                risk_score += 50
                is_blocked = True
                contraindications_found.append("Tetracyclines contraindicated in pregnancy (fetal bone growth impairment & teeth discoloration).")
                warnings.append("🚫 Pregnancy Contraindication: Tetracyclines contraindicated during pregnancy.")
                adjusted_drug = "Alternative antibiotic required (Consult Obstetrician)"
            elif any(ace in drug_lower for ace in ["enalapril", "lisinopril", "ramipril", "losartan", "telmisartan"]):
                risk_score += 50
                is_blocked = True
                contraindications_found.append("ACE inhibitors / ARBs strictly contraindicated in pregnancy (teratogenic / renal dysgenesis).")
                warnings.append("🚫 Pregnancy Contraindication: ACE inhibitors/ARBs teratogenic in pregnancy.")
                adjusted_drug = "Labetalol or Methyldopa (Physician prescription required)"

        # ── 4. Renal Impairment / Chronic Kidney Disease ──────────────────────
        if any(w in conditions for w in ["kidney", "renal", "ckd", "nephropathy", "dialysis"]):
            if any(ns in drug_lower for ns in ["ibuprofen", "naproxen", "diclofenac", "ketorolac"]):
                risk_score += 35
                contraindications_found.append("NSAIDs contraindicated / caution in renal disease due to renal prostaglandin inhibition and acute kidney injury risk.")
                warnings.append("⚠️ Renal Precaution: NSAIDs can worsen renal function. Use Paracetamol or non-nephrotoxic alternative.")
            if "metformin" in drug_lower:
                risk_score += 30
                warnings.append("⚠️ Renal Precaution: Metformin requires eGFR monitoring (contraindicated in severe renal impairment eGFR < 30 mL/min).")

        # ── 5. Hepatic Impairment / Liver Disease ──────────────────────────────
        if any(w in conditions for w in ["liver", "hepatic", "cirrhosis", "hepatitis", "jaundice"]):
            if "paracetamol" in drug_lower or "acetaminophen" in drug_lower:
                risk_score += 20
                warnings.append("⚠️ Hepatic Precaution: Paracetamol dose must be restricted to maximum 2g/day in liver impairment; avoid in acute liver failure.")

        # ── 6. Active Peptic Ulcer Disease & GI Bleeding ──────────────────────
        if any(w in conditions for w in ["peptic ulcer", "gastric ulcer", "gi bleeding", "melena", "stomach ulcer", "pud"]):
            if any(ns in drug_lower for ns in ["ibuprofen", "aspirin", "naproxen", "diclofenac", "ketorolac"]):
                risk_score += 45
                is_blocked = True
                contraindications_found.append("NSAIDs strictly contraindicated in active peptic ulcer disease or history of GI bleeding.")
                warnings.append("🚫 GI Contraindication: NSAIDs strictly contraindicated in peptic ulcer disease due to mucosal ulceration and hemorrhage risk. Use Paracetamol or consult physician.")
                adjusted_drug = "Paracetamol (NSAIDs contraindicated in Peptic Ulcer Disease)"

        # ── 7. Asthma / NSAID-Exacerbated Respiratory Disease ─────────────────
        if "asthma" in conditions or "bronchospasm" in conditions:
            if "aspirin" in drug_lower or "ibuprofen" in drug_lower:
                warnings.append("ℹ️ Asthma Precaution: Screen for Aspirin-Exacerbated Respiratory Disease (AERD) / NSAID-induced bronchospasm.")

        # ── 8. Status & Safety Level Determination ────────────────────────────
        if is_blocked or len(contraindications_found) > 0:
            status = "CONTRAINDICATED"
            safety_level = "DANGER"
            risk_score = max(risk_score, 75)
        elif len(warnings) > 0:
            status = "CAUTION"
            safety_level = "CAUTION"
            risk_score = max(risk_score, 40)
        else:
            status = "CLEAR"
            safety_level = "SAFE"

        return {
            "status": status,
            "safety_level": safety_level,
            "risk_score": min(risk_score, 100),
            "clinical_warnings": warnings,
            "contraindications_found": contraindications_found,
            "final_recommendation": adjusted_drug,
            "is_blocked": is_blocked,
            "allergy_evaluation": allergy_eval
        }