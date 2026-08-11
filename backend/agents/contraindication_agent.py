import os
import json
from pydantic import BaseModel, Field
from typing import List
from dotenv import load_dotenv

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

load_dotenv()
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY")) if HAS_GROQ and os.getenv("GROQ_API_KEY") else None


class ContraindicationAgent:

    def evaluate(self, patient_profile, final_decision, triage):
        if groq_client:
            try:
                return self._evaluate_with_groq(patient_profile, final_decision, triage)
            except Exception as e:
                print(f"ContraindicationAgent Groq error: {e}")
                return self._evaluate_rule_based(patient_profile, final_decision, triage)

        return self._evaluate_rule_based(patient_profile, final_decision, triage)

    def _evaluate_with_groq(self, patient_profile, final_decision, triage):
        triage_score = triage.get("score", 20)
        prompt = f"""You are a strict Clinical Pharmacologist & Drug Safety Evaluator.
Review the proposed treatment plan for drug safety, allergies, and contraindications.

Patient Profile:
- Age: {patient_profile["age"]}
- Gender: {patient_profile["gender"]}
- Symptoms: {patient_profile["symptoms"]}
- Pre-existing Conditions: {patient_profile["conditions"]}
- Allergies: {patient_profile["allergies"]}

Proposed Treatment:
- Predicted Disease: {final_decision["predicted_disease"]}
- Recommended Drug: {final_decision["recommended_drug"]}
- Dosage: {final_decision["dosage"]}

Triage Level: {triage["level"]} (Clinical Severity Score: {triage_score})

Instructions:
1. Output JSON only.
2. Calculate a realistic risk_score (0-100) reflecting patient severity (base score = {triage_score}).
3. Set safety_level to 'SAFE', 'CAUTION', or 'UNSAFE'.
4. Provide specific clinical_warnings.

JSON Schema:
{{
  "safety_level": "SAFE|CAUTION|UNSAFE",
  "risk_score": {triage_score},
  "clinical_warnings": ["Warning 1"],
  "final_recommendation": "{final_decision['recommended_drug']}"
}}"""

        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You evaluate drug safety and contraindications. Output JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        parsed = json.loads(response.choices[0].message.content)
        # Ensure risk_score is at least triage_score
        parsed["risk_score"] = max(parsed.get("risk_score", triage_score), triage_score)
        return parsed

    def _evaluate_rule_based(self, patient_profile, final_decision, triage):
        age = patient_profile["age"]
        conditions = str(patient_profile["conditions"]).lower()
        allergies = str(patient_profile.get("allergies", "")).lower()
        structured = patient_profile["structured_symptoms"]
        drug = final_decision["recommended_drug"]
        drug_lower = drug.lower()

        # Start with the clinical triage score so safety risk score aligns
        triage_score = triage.get("score", 20)
        risk_score = triage_score
        warnings = []
        adjusted_drug = drug

        # Allergy Checks
        if any(a in allergies for a in [drug_lower, drug_lower.split()[0] if drug_lower else ""]) and allergies not in ("none", "nil", "n/a", ""):
            risk_score += 50
            warnings.append(f"SEVERE ALLERGY WARNING: Patient is allergic to {drug}.")
            adjusted_drug = "Alternative medication required — consult physician"

        if "penicillin" in allergies and any(x in drug_lower for x in ["amoxicillin", "ampicillin", "augmentin"]):
            risk_score += 40
            warnings.append("Penicillin allergy detected — cross-reactivity risk with Amoxicillin/Ampicillin.")
            adjusted_drug = "Azithromycin or alternative antibiotic recommended"

        if "dengue" in str(final_decision.get("predicted_disease", "")).lower():
            if any(x in drug_lower for x in ["ibuprofen", "aspirin", "naproxen", "diclofenac", "nsaid"]):
                risk_score += 45
                warnings.append("CRITICAL: NSAIDs/Aspirin are CONTRAINDICATED in Dengue — risk of bleeding.")
                adjusted_drug = "Paracetamol (Acetaminophen) only — NSAIDs strictly avoided"

        if age >= 65:
            risk_score += 10
            warnings.append("Elderly patient — monitor drug tolerance closely.")
        if age <= 5:
            risk_score += 10
            warnings.append("Pediatric patient — weight-based dosage adjustment required.")

        if "kidney" in conditions or "renal" in conditions:
            risk_score += 15
            warnings.append("Kidney/renal condition detected — dosage adjustment required.")
        if "liver" in conditions:
            risk_score += 15
            warnings.append("Liver condition detected — caution with hepatically metabolized drugs.")

        if risk_score >= 60:
            safety_level = "UNSAFE"
        elif risk_score >= 35:
            safety_level = "CAUTION"
        else:
            safety_level = "SAFE"

        return {
            "safety_level": safety_level,
            "risk_score": min(risk_score, 95),
            "clinical_warnings": warnings if warnings else ["✅ No specific allergy or safety concerns detected."],
            "final_recommendation": adjusted_drug
        }
