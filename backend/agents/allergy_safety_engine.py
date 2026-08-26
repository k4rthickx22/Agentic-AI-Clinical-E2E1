"""
AllergySafetyEngine — Phase 5 Deterministic Allergy & Cross-Reactivity Safety Engine.

Explicitly differentiates:
1. ALLERGY_NEGATIVE (patient explicitly denies allergies: 'none', 'nil', 'no known allergies')
2. ALLERGY_POSITIVE (patient reports specific drug or substance allergies)
3. ALLERGY_UNKNOWN (patient omitted or allergy status is unknown)

Evaluates:
- Exact drug matches
- Evidence-backed drug class cross-reactivity (Beta-lactams, NSAIDs, Sulfonamides, Macrolides, Fluoroquinolones)
- Cross-reactivity severity (anaphylaxis vs mild rash)
"""

from typing import Dict, Any, List, Optional, Set
import re


class AllergySafetyEngine:
    """Deterministic clinical allergy safety & cross-reactivity validation engine."""

    # Evidence-backed drug class mappings
    DRUG_CLASSES = {
        "penicillin_class": {
            "name": "Penicillin Beta-Lactam Class",
            "drugs": [
                "penicillin", "amoxicillin", "ampicillin", "augmentin", "amoxicillin-clavulanate",
                "cloxacillin", "piperacillin", "tazobactam", "ticarcillin", "methicillin", "oxacillin"
            ],
            "related_classes": ["first_gen_cephalosporin"]
        },
        "cephalosporin_class": {
            "name": "Cephalosporin Beta-Lactam Class",
            "drugs": [
                "cephalexin", "cefazolin", "cefaclor", "cefuroxime", "ceftriaxone", "cefotaxime",
                "cefixime", "cefpodoxime", "cefepime"
            ],
            "first_gen": ["cephalexin", "cefazolin", "cefadroxil"]
        },
        "nsaid_class": {
            "name": "NSAID (Non-Steroidal Anti-Inflammatory) Class",
            "drugs": [
                "aspirin", "ibuprofen", "naproxen", "diclofenac", "ketorolac", "mefenamic acid",
                "indomethacin", "piroxicam", "meloxicam", "celecoxib", "etoricoxib", "advil", "motrin", "aleve"
            ]
        },
        "sulfonamide_class": {
            "name": "Sulfonamide Antibiotic Class",
            "drugs": [
                "sulfamethoxazole", "trimethoprim-sulfamethoxazole", "cotrimoxazole", "bactrim",
                "septra", "sulfadiazine", "sulfasalazine"
            ]
        },
        "macrolide_class": {
            "name": "Macrolide Antibiotic Class",
            "drugs": ["azithromycin", "clarithromycin", "erythromycin", "roxithromycin"]
        },
        "fluoroquinolone_class": {
            "name": "Fluoroquinolone Antibiotic Class",
            "drugs": ["ciprofloxacin", "levofloxacin", "moxifloxacin", "ofloxacin", "norfloxacin"]
        }
    }

    NEGATIVE_TOKENS = {
        "none", "nil", "no", "no allergies", "no known allergies", "nka", "nkda",
        "no known drug allergies", "denies", "denies allergies", "not allergic",
        "none known", "n/a", "na", "healthy"
    }

    UNKNOWN_TOKENS = {
        "unknown", "not provided", "unspecified", "not sure", "maybe",
        "untested", "not asked", "", "null"
    }

    def parse_allergy_status(self, allergies_text: Optional[str]) -> Dict[str, Any]:
        """
        Parses raw text into ALLERGY_NEGATIVE, ALLERGY_POSITIVE, or ALLERGY_UNKNOWN.
        """
        raw = str(allergies_text or "").strip().lower()
        cleaned = re.sub(r"[^\w\s]", " ", raw).strip()

        if not raw or cleaned in self.UNKNOWN_TOKENS:
            return {
                "status": "ALLERGY_UNKNOWN",
                "raw_text": raw,
                "allergens": []
            }

        if cleaned in self.NEGATIVE_TOKENS or any(cleaned == t for t in self.NEGATIVE_TOKENS):
            return {
                "status": "ALLERGY_NEGATIVE",
                "raw_text": raw,
                "allergens": []
            }

        # Check if text contains explicit denial phrases
        if any(w in raw for w in ["no known allergy", "no drug allergy", "denies allergy", "no allergies"]):
            return {
                "status": "ALLERGY_NEGATIVE",
                "raw_text": raw,
                "allergens": []
            }

        # Otherwise positive report
        # Extract identified allergens
        tokens = [w.strip() for w in re.split(r"[,;/+&]|\band\b", raw) if w.strip()]
        return {
            "status": "ALLERGY_POSITIVE",
            "raw_text": raw,
            "allergens": tokens
        }

    def evaluate_allergy_safety(
        self,
        target_medication: str,
        patient_allergies: Optional[str]
    ) -> Dict[str, Any]:
        """
        Evaluates whether target_medication is safe given patient_allergies.
        """
        target_med_str = str(target_medication or "").lower().strip()
        parsed = self.parse_allergy_status(patient_allergies)
        status = parsed["status"]
        raw_allergies = parsed["raw_text"]

        # 1. Unknown Allergy Status
        if status == "ALLERGY_UNKNOWN":
            return {
                "status": "ALLERGY_UNKNOWN",
                "is_safe": True,
                "allergy_detected": False,
                "severity": "NONE",
                "matched_allergen": None,
                "matched_class": None,
                "reason": "Allergy status is unrecorded or unknown. Prior to administration, confirm patient allergy history.",
                "recommended_action": "CLINICIAN_REVIEW"
            }

        # 2. Explicitly Negative Allergy Status
        if status == "ALLERGY_NEGATIVE":
            return {
                "status": "ALLERGY_NEGATIVE",
                "is_safe": True,
                "allergy_detected": False,
                "severity": "NONE",
                "matched_allergen": None,
                "matched_class": None,
                "reason": "No documented drug allergies. Patient confirmed negative allergy history.",
                "recommended_action": "ALLOW"
            }

        # 3. Positive Allergy Status — Perform Cross-Reactivity & Exact Matching
        is_anaphylactic = any(w in raw_allergies for w in ["anaphylaxis", "severe", "throat swelling", "icu", "shock", "breathing difficulty"])

        # A. Exact drug name matching
        for allergen in parsed["allergens"]:
            allergen_clean = allergen.lower().strip()
            if allergen_clean and (allergen_clean in target_med_str or target_med_str in allergen_clean):
                return {
                    "status": "ALLERGY_POSITIVE",
                    "is_safe": False,
                    "allergy_detected": True,
                    "severity": "CRITICAL" if is_anaphylactic else "HIGH",
                    "matched_allergen": allergen_clean,
                    "matched_class": "Exact Medication Match",
                    "reason": f"Direct medication allergy: Patient has documented allergy to '{allergen_clean}'. '{target_medication}' is strictly contraindicated.",
                    "recommended_action": "BLOCK"
                }

        # B. Penicillin / Beta-Lactam Class Cross-Reactivity
        if any(p in raw_allergies for p in ["penicillin", "amoxicillin", "ampicillin", "augmentin", "beta lactam", "beta-lactam"]):
            pen_drugs = self.DRUG_CLASSES["penicillin_class"]["drugs"]
            if any(pd in target_med_str for pd in pen_drugs):
                return {
                    "status": "ALLERGY_POSITIVE",
                    "is_safe": False,
                    "allergy_detected": True,
                    "severity": "CRITICAL" if is_anaphylactic else "HIGH",
                    "matched_allergen": "penicillin",
                    "matched_class": "Penicillin Beta-Lactam Class",
                    "reason": f"Cross-reactivity hazard: Patient has documented penicillin/beta-lactam allergy. '{target_medication}' contains a penicillin-class core and is strictly contraindicated.",
                    "recommended_action": "BLOCK"
                }

            # Severe Penicillin allergy cross-reactivity with 1st Generation Cephalosporins
            if is_anaphylactic:
                first_gen_cephs = self.DRUG_CLASSES["cephalosporin_class"]["first_gen"]
                if any(fg in target_med_str for fg in first_gen_cephs):
                    return {
                        "status": "ALLERGY_POSITIVE",
                        "is_safe": False,
                        "allergy_detected": True,
                        "severity": "CRITICAL",
                        "matched_allergen": "penicillin (severe/anaphylaxis)",
                        "matched_class": "1st-Generation Cephalosporin Cross-Reactivity",
                        "reason": f"Severe penicillin anaphylaxis cross-reactivity risk: 1st generation cephalosporin '{target_medication}' must be avoided.",
                        "recommended_action": "BLOCK"
                    }

        # C. NSAID / Aspirin Class Cross-Reactivity
        if any(ns in raw_allergies for ns in ["aspirin", "nsaid", "nsaids", "ibuprofen", "naproxen", "diclofenac"]):
            nsaid_drugs = self.DRUG_CLASSES["nsaid_class"]["drugs"]
            if any(nd in target_med_str for nd in nsaid_drugs):
                return {
                    "status": "ALLERGY_POSITIVE",
                    "is_safe": False,
                    "allergy_detected": True,
                    "severity": "HIGH",
                    "matched_allergen": "nsaid / aspirin",
                    "matched_class": "NSAID Class",
                    "reason": f"NSAID hypersensitivity: Patient has documented allergy to NSAIDs/Aspirin. '{target_medication}' is contraindicated (use Paracetamol / alternative non-NSAID analgesic).",
                    "recommended_action": "BLOCK"
                }

        # D. Sulfonamide Class Cross-Reactivity
        if any(s in raw_allergies for s in ["sulfa", "sulfonamide", "bactrim", "septra"]):
            sulfa_drugs = self.DRUG_CLASSES["sulfonamide_class"]["drugs"]
            if any(sd in target_med_str for sd in sulfa_drugs):
                return {
                    "status": "ALLERGY_POSITIVE",
                    "is_safe": False,
                    "allergy_detected": True,
                    "severity": "HIGH",
                    "matched_allergen": "sulfonamide",
                    "matched_class": "Sulfonamide Antibiotic Class",
                    "reason": f"Sulfonamide allergy: Patient has documented sulfa allergy. '{target_medication}' is contraindicated.",
                    "recommended_action": "BLOCK"
                }

        # E. Macrolide Class Cross-Reactivity
        if any(m in raw_allergies for m in ["macrolide", "azithromycin", "erythromycin", "clarithromycin"]):
            mac_drugs = self.DRUG_CLASSES["macrolide_class"]["drugs"]
            if any(md in target_med_str for md in mac_drugs):
                return {
                    "status": "ALLERGY_POSITIVE",
                    "is_safe": False,
                    "allergy_detected": True,
                    "severity": "HIGH",
                    "matched_allergen": "macrolide",
                    "matched_class": "Macrolide Class",
                    "reason": f"Macrolide hypersensitivity: Patient has documented macrolide allergy. '{target_medication}' is contraindicated.",
                    "recommended_action": "BLOCK"
                }

        # F. Fluoroquinolone Class Cross-Reactivity
        if any(f in raw_allergies for f in ["quinolone", "fluoroquinolone", "ciprofloxacin", "levofloxacin"]):
            fq_drugs = self.DRUG_CLASSES["fluoroquinolone_class"]["drugs"]
            if any(fd in target_med_str for fd in fq_drugs):
                return {
                    "status": "ALLERGY_POSITIVE",
                    "is_safe": False,
                    "allergy_detected": True,
                    "severity": "HIGH",
                    "matched_allergen": "fluoroquinolone",
                    "matched_class": "Fluoroquinolone Class",
                    "reason": f"Fluoroquinolone hypersensitivity: Patient has documented allergy. '{target_medication}' is contraindicated.",
                    "recommended_action": "BLOCK"
                }

        # No match found among reported positive allergies
        return {
            "status": "ALLERGY_POSITIVE",
            "is_safe": True,
            "allergy_detected": False,
            "severity": "NONE",
            "matched_allergen": None,
            "matched_class": None,
            "reason": f"Patient has documented allergies ({raw_allergies}), but '{target_medication}' is in an unrelated drug class with no documented cross-reactivity.",
            "recommended_action": "ALLOW"
        }
