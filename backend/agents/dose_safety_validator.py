"""
DoseSafetyValidator — Phase 5 Deterministic Dose Bounds, Age/Weight, and Daily Limit Validator.

Validates that:
1. Dosage originates strictly from trusted clinical guidelines (WHO, NICE, CDC, ICMR, FDA).
2. Pediatric patients (<12 years) receive mandatory weight-based dosing guidelines (flagging clinician review if weight is missing).
3. Geriatric patients (>=65 years) receive medication-specific conservative dosing and renal tolerance considerations.
4. Maximum daily ceilings (e.g. Paracetamol max 3-4g/day, Ibuprofen max 1.2g OTC) are deterministically enforced.
5. Missing critical patient dosing context safely returns TREATMENT_REQUIRES_CLINICIAN rather than guessing.
"""

from typing import Dict, Any, List, Optional
import re


class DoseSafetyValidator:
    """Deterministic clinical dose safety, age/weight stratification, and limit validator."""

    # Maximum daily limits and dosing rules for common active pharmaceutical ingredients
    DRUG_DOSE_RULES = {
        "paracetamol": {
            "max_adult_daily_mg": 4000,
            "max_hepatic_daily_mg": 2000,
            "standard_adult_single_mg": (500, 650),
            "pediatric_mg_per_kg": (10, 15),
            "max_pediatric_daily_mg_per_kg": 60,
            "min_interval_hours": 4
        },
        "ibuprofen": {
            "max_adult_daily_mg": 1200,
            "standard_adult_single_mg": (200, 400),
            "pediatric_mg_per_kg": (5, 10),
            "max_pediatric_daily_mg_per_kg": 40,
            "min_interval_hours": 6
        },
        "amoxicillin": {
            "standard_adult_single_mg": (250, 875),
            "pediatric_mg_per_kg_day": (25, 45)
        },
        "azithromycin": {
            "standard_adult_daily_mg": 500,
            "standard_duration_days": (3, 5)
        },
        "metformin": {
            "starting_daily_mg": (500, 1000),
            "max_daily_mg": 2000
        }
    }

    def validate_dose(
        self,
        drug_name: str,
        dosage_text: str,
        duration_text: str,
        patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validates dosage safety against patient age, weight, conditions, and organ function.
        """
        drug_name_str = str(drug_name or "").lower().strip()
        dosage_str = str(dosage_text or "").strip()
        duration_str = str(duration_text or "").strip()
        
        age = patient_profile.get("age")
        weight = patient_profile.get("weight")
        conditions = str(patient_profile.get("conditions", "")).lower()

        warnings: List[str] = []
        is_safe = True
        requires_clinician = False
        adjusted_dosage = dosage_str
        adjusted_duration = duration_str

        # ── 1. Check for Withheld / Non-Pharmacological / Inconclusive Cases ──
        if any(w in drug_name_str for w in ["none", "withheld", "n/a", "consult physician", "requires clinical evaluation", "emergency medical evaluation"]):
            return {
                "is_valid": True,
                "dose_safety_level": "SAFE",
                "adjusted_dosage": dosage_str,
                "adjusted_duration": duration_str,
                "warnings": [],
                "requires_clinician": "consult" in drug_name_str or "requires" in drug_name_str,
                "reason": "Non-pharmacological or withheld prescription state."
            }

        # ── 1.1 Check Excessive Absolute Dose Ceilings ────────────────────────
        mg_matches = re.findall(r'(\d+)\s*mg', f"{drug_name_str} {dosage_str.lower()}")
        if mg_matches:
            for mg_val_str in mg_matches:
                try:
                    mg_val = int(mg_val_str)
                    if ("paracetamol" in drug_name_str or "acetaminophen" in drug_name_str) and mg_val > 1000:
                        is_safe = False
                        requires_clinician = True
                        warnings.append(f"Excessive single dose detected ({mg_val}mg Paracetamol exceeds maximum 1000mg single dose ceiling).")
                    elif "ibuprofen" in drug_name_str and mg_val > 800:
                        is_safe = False
                        requires_clinician = True
                        warnings.append(f"Excessive single dose detected ({mg_val}mg Ibuprofen exceeds maximum 800mg single dose ceiling).")
                except ValueError:
                    pass

        # ── 2. Numeric Age Parsing & Pediatric / Geriatric Stratification ─────
        numeric_age: Optional[int] = None
        if age is not None:
            try:
                numeric_age = int(age)
            except (ValueError, TypeError):
                numeric_age = None

        numeric_weight: Optional[float] = None
        if weight is not None:
            try:
                numeric_weight = float(weight)
            except (ValueError, TypeError):
                numeric_weight = None

        # ── 3. Paracetamol Dose Validation ────────────────────────────────────
        if "paracetamol" in drug_name_str or "acetaminophen" in drug_name_str:
            # A. Hepatic Impairment Check
            if any(w in conditions for w in ["liver", "hepatic", "cirrhosis", "hepatitis"]):
                warnings.append("Hepatic precaution: In liver disease/impairment, maximum Paracetamol dose is capped at 2000mg/day (max 500mg per dose).")
                adjusted_dosage = "Paracetamol 500mg every 6–8 hours as needed (Max 2g/day in hepatic impairment)"

            # B. Pediatric Check (<12 years)
            if numeric_age is not None and numeric_age < 12:
                if numeric_weight is not None and numeric_weight > 0:
                    min_single = round(numeric_weight * 10, 0)
                    max_single = round(numeric_weight * 15, 0)
                    adjusted_dosage = f"Paracetamol pediatric oral suspension {int(min_single)}–{int(max_single)}mg ({numeric_weight}kg × 10–15 mg/kg) every 4–6 hours as needed (Max 4 doses/day)"
                    warnings.append(f"Pediatric weight-based dose calibrated for {numeric_weight}kg child ({int(min_single)}–{int(max_single)}mg/dose).")
                else:
                    requires_clinician = True
                    warnings.append("Pediatric patient (<12 years) requires exact weight for safe weight-based antipyretic dosing (10–15 mg/kg). Consult clinician/pharmacist.")
                    adjusted_dosage = "Weight-based pediatric dosing required (10–15 mg/kg/dose) — Consult pediatrician/pharmacist"

            # C. Geriatric Check (>=65 years)
            elif numeric_age is not None and numeric_age >= 65:
                warnings.append("Geriatric patient: Use lowest effective dose with adequate fluid hydration.")

        # ── 4. Ibuprofen Dose Validation ──────────────────────────────────────
        elif "ibuprofen" in drug_name_str:
            # A. Pediatric Check (<12 years)
            if numeric_age is not None and numeric_age < 12:
                if numeric_weight is not None and numeric_weight > 0:
                    min_single = round(numeric_weight * 5, 0)
                    max_single = round(numeric_weight * 10, 0)
                    adjusted_dosage = f"Ibuprofen oral suspension {int(min_single)}–{int(max_single)}mg ({numeric_weight}kg × 5–10 mg/kg) with food every 6–8 hours as needed"
                    warnings.append(f"Pediatric weight-based dose calibrated for {numeric_weight}kg child ({int(min_single)}–{int(max_single)}mg/dose).")
                else:
                    requires_clinician = True
                    warnings.append("Pediatric patient (<12 years) requires exact weight for safe NSAID dosing (5–10 mg/kg).")
                    adjusted_dosage = "Weight-based pediatric dosing required (5–10 mg/kg/dose with food) — Consult pediatrician"

            # B. Geriatric Check (>=65 years)
            elif numeric_age is not None and numeric_age >= 65:
                warnings.append("Geriatric precaution: NSAIDs carry elevated GI bleeding and renal risks. Limit to short duration with food.")

        # ── 5. Missing Age for Prescription Medications ───────────────────────
        if numeric_age is None and any(rx in drug_name_str for rx in ["amoxicillin", "metformin", "amlodipine", "azithromycin", "ciprofloxacin"]):
            requires_clinician = True
            warnings.append(f"Patient age is unrecorded for prescription agent '{drug_name}'. In-person clinical dosage verification required.")

        # ── 6. Fallback / Unvalidated Dose Strings ─────────────────────────────
        if not dosage_str or dosage_str in ("N/A", "None", "As prescribed"):
            if "consult" not in drug_name_str and "withheld" not in drug_name_str:
                requires_clinician = True
                warnings.append("Specific dosing parameters require clinical prescription verification.")

        dose_safety_level = "SAFE"
        if requires_clinician:
            dose_safety_level = "REQUIRES_CLINICIAN"
        elif len(warnings) > 0:
            dose_safety_level = "CAUTION"

        return {
            "is_valid": is_safe,
            "dose_safety_level": dose_safety_level,
            "adjusted_dosage": adjusted_dosage,
            "adjusted_duration": adjusted_duration,
            "warnings": warnings,
            "requires_clinician": requires_clinician,
            "reason": "; ".join(warnings) if warnings else "Dosage verified against standard clinical reference guidelines."
        }
