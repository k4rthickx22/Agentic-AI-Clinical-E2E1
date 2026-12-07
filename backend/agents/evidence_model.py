"""
EvidenceModel — 3-Valued Clinical Evidence Representation.

Distinguishes:
- POSITIVE: Symptom or finding explicitly confirmed present by patient.
- NEGATIVE: Symptom or finding explicitly denied/confirmed absent (e.g. "no fever", answer "No" to fever question).
- UNKNOWN: Symptom or finding not reported or unanswered. NEVER conflated with NEGATIVE.
"""

from enum import Enum
from typing import Dict, Any, Optional, Set, List
from pydantic import BaseModel, Field


class FindingState(str, Enum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    UNKNOWN = "UNKNOWN"


class ClinicalEvidence(BaseModel):
    findings: Dict[str, FindingState] = Field(default_factory=dict)
    chief_symptom: Optional[str] = None
    duration_days: Optional[float] = None
    severity: Optional[str] = "unknown"
    age: Optional[int] = None
    gender: Optional[str] = None
    allergies: List[str] = Field(default_factory=list)
    conditions: List[str] = Field(default_factory=list)
    raw_symptoms_text: str = ""

    def set_finding(self, name: str, state: FindingState):
        self.findings[name.lower().strip()] = state

    def get_state(self, name: str) -> FindingState:
        return self.findings.get(name.lower().strip(), FindingState.UNKNOWN)

    def is_positive(self, name: str) -> bool:
        return self.get_state(name) == FindingState.POSITIVE

    def is_negative(self, name: str) -> bool:
        return self.get_state(name) == FindingState.NEGATIVE

    def is_unknown(self, name: str) -> bool:
        return self.get_state(name) == FindingState.UNKNOWN

    def positive_findings_list(self) -> List[str]:
        return [k for k, v in self.findings.items() if v == FindingState.POSITIVE]

    def negative_findings_list(self) -> List[str]:
        return [k for k, v in self.findings.items() if v == FindingState.NEGATIVE]

    def unknown_findings_list(self, candidates: List[str]) -> List[str]:
        return [c for c in candidates if self.get_state(c) == FindingState.UNKNOWN]

    @classmethod
    def from_extracted_symptoms(cls, extracted: Dict[str, Any], raw_text: str, age: Optional[int] = None, gender: Optional[str] = None, allergies: Any = None, conditions: Any = None) -> "ClinicalEvidence":
        evidence = cls(raw_symptoms_text=raw_text, age=age, gender=gender)
        
        # Parse allergy string or list
        if isinstance(allergies, list):
            evidence.allergies = [str(a).strip() for a in allergies if a]
        elif isinstance(allergies, str) and allergies.lower() not in ["none", "nil", "no", ""]:
            evidence.allergies = [a.strip() for a in allergies.split(",") if a.strip()]

        # Parse conditions string or list
        if isinstance(conditions, list):
            evidence.conditions = [str(c).strip() for c in conditions if c]
        elif isinstance(conditions, str) and conditions.lower() not in ["none", "nil", "no", ""]:
            evidence.conditions = [c.strip() for c in conditions.split(",") if c.strip()]

        # Explicit positive symptoms
        pos_symptoms = extracted.get("positive_symptoms", [])
        for p in pos_symptoms:
            evidence.set_finding(p, FindingState.POSITIVE)

        # Explicit negative symptoms (denials)
        neg_symptoms = extracted.get("negative_symptoms", [])
        for n in neg_symptoms:
            evidence.set_finding(n, FindingState.NEGATIVE)

        # Direct boolean dictionary support (e.g. {"headache": True, "fever": False})
        for k, v in extracted.items():
            if k not in ["positive_symptoms", "negative_symptoms", "duration_days", "severity"]:
                if v is True:
                    evidence.set_finding(k, FindingState.POSITIVE)
                elif v is False:
                    evidence.set_finding(k, FindingState.NEGATIVE)

        # Handle explicit duration & severity
        if "duration_days" in extracted and isinstance(extracted["duration_days"], (int, float)):
            evidence.duration_days = float(extracted["duration_days"])
        if "severity" in extracted and isinstance(extracted["severity"], str):
            evidence.severity = extracted["severity"].lower()

        # Text-based verification for explicit positive / negative mentions
        text_lower = raw_text.lower()
        if "fever" in text_lower or "temp" in text_lower:
            if any(neg in text_lower for neg in ["no fever", "without fever", "no sign of fever", "fever: no", "afebrile", "denies fever"]):
                evidence.set_finding("fever", FindingState.NEGATIVE)
            elif any(pos in text_lower for pos in ["have fever", "high fever", "feverish", "fever", "temperature"]):
                if not evidence.is_negative("fever"):
                    evidence.set_finding("fever", FindingState.POSITIVE)

        return evidence
