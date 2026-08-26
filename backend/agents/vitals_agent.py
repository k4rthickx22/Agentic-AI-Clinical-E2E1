"""
Vitals Agent — Real-Time Physiological Vitals Analysis & NEWS2 Early Warning System
Calculates National Early Warning Score (NEWS2) and clinical risk alerts.
"""
from typing import Dict, Any, Optional

class VitalsAgent:
    """
    Computes NEWS2 (National Early Warning Score) standardized by the Royal College of Physicians.
    Evaluates:
    - Systolic Blood Pressure (SBP)
    - Heart Rate / Pulse (HR)
    - Respiratory Rate (RR)
    - Temperature (Temp)
    - Oxygen Saturation (SpO2)
    - Blood Glucose (optional)
    """

    def evaluate_vitals(self, vitals: Dict[str, Any]) -> Dict[str, Any]:
        sbp = self._to_float(vitals.get("systolic_bp") or vitals.get("sbp"))
        dbp = self._to_float(vitals.get("diastolic_bp") or vitals.get("dbp"))
        hr = self._to_float(vitals.get("heart_rate") or vitals.get("pulse") or vitals.get("hr"))
        rr = self._to_float(vitals.get("respiratory_rate") or vitals.get("rr"))
        spo2 = self._to_float(vitals.get("spo2") or vitals.get("oxygen_saturation"))
        temp = self._to_float(vitals.get("temperature") or vitals.get("temp"))
        glucose = self._to_float(vitals.get("glucose") or vitals.get("blood_sugar"))

        news2_score = 0
        breakdown = {}
        alerts = []

        # 1. Respiration Rate (breaths/min)
        if rr is not None:
            if rr <= 8:
                score = 3
                alerts.append("Severe Bradypnea (≤8 bpm) — critical respiratory depression")
            elif 9 <= rr <= 11:
                score = 1
            elif 12 <= rr <= 20:
                score = 0
            elif 21 <= rr <= 24:
                score = 2
            else: # >= 25
                score = 3
                alerts.append("Severe Tachypnea (≥25 bpm) — acute respiratory distress")
            news2_score += score
            breakdown["respiratory_rate"] = {"value": rr, "score": score}

        # 2. Oxygen Saturation (SpO2 %)
        if spo2 is not None:
            if spo2 <= 91:
                score = 3
                alerts.append(f"Severe Hypoxemia (SpO2 {spo2}%) — immediate oxygenation indicated")
            elif 92 <= spo2 <= 93:
                score = 2
                alerts.append(f"Moderate Hypoxemia (SpO2 {spo2}%)")
            elif 94 <= spo2 <= 95:
                score = 1
            else: # >= 96
                score = 0
            news2_score += score
            breakdown["spo2"] = {"value": spo2, "score": score}

        # 3. Systolic Blood Pressure (mmHg)
        if sbp is not None:
            if sbp <= 90:
                score = 3
                alerts.append(f"Severe Hypotension (SBP {sbp} mmHg) — risk of shock / hypoperfusion")
            elif 91 <= sbp <= 100:
                score = 2
                alerts.append(f"Mild Hypotension (SBP {sbp} mmHg)")
            elif 101 <= sbp <= 110:
                score = 1
            elif 111 <= sbp <= 219:
                score = 0
            else: # >= 220
                score = 3
                alerts.append(f"Hypertensive Crisis (SBP {sbp} mmHg) — urgent stabilization required")
            news2_score += score
            breakdown["systolic_bp"] = {"value": sbp, "score": score}

        # 4. Heart Rate / Pulse (bpm)
        if hr is not None:
            if hr <= 40:
                score = 3
                alerts.append(f"Severe Bradycardia ({hr} bpm) — hemodynamic compromise risk")
            elif 41 <= hr <= 50:
                score = 1
            elif 51 <= hr <= 90:
                score = 0
            elif 91 <= hr <= 110:
                score = 1
            elif 111 <= hr <= 130:
                score = 2
                alerts.append(f"Moderate Tachycardia ({hr} bpm)")
            else: # >= 131
                score = 3
                alerts.append(f"Severe Tachycardia ({hr} bpm) — evaluate for sepsis or arrhythmia")
            news2_score += score
            breakdown["heart_rate"] = {"value": hr, "score": score}

        # 5. Temperature (°F or °C)
        if temp is not None:
            # Convert °F to °C if > 45
            temp_c = (temp - 32) * 5 / 9 if temp > 45 else temp
            if temp_c <= 35.0:
                score = 3
                alerts.append(f"Severe Hypothermia ({temp}°F / {temp_c:.1f}°C)")
            elif 35.1 <= temp_c <= 36.0:
                score = 1
            elif 36.1 <= temp_c <= 38.0:
                score = 0
            elif 38.1 <= temp_c <= 39.0:
                score = 1
            else: # >= 39.1 (102.4°F)
                score = 2
                alerts.append(f"High Pyrexia / Fever ({temp}°F / {temp_c:.1f}°C)")
            news2_score += score
            breakdown["temperature"] = {"value": temp, "score": score}

        # 6. Blood Glucose check
        if glucose is not None:
            if glucose < 70:
                alerts.append(f"Hypoglycemia ({glucose} mg/dL) — risk of loss of consciousness")
            elif glucose > 300:
                alerts.append(f"Severe Hyperglycemia ({glucose} mg/dL) — evaluate for DKA/HHS")

        # Risk Classification
        if news2_score >= 7 or any("Severe" in a for a in alerts):
            risk_level = "HIGH"
            clinical_action = "Urgent emergency medical evaluation & immediate stabilization required."
            color = "#ff453a"
        elif news2_score >= 5 or any(b.get("score") == 3 for b in breakdown.values()):
            risk_level = "MEDIUM"
            clinical_action = "Prompt clinical assessment by healthcare professional within 1 hour."
            color = "#ffd60a"
        elif news2_score >= 1:
            risk_level = "LOW"
            clinical_action = "Routine clinical monitoring and symptomatic supportive care."
            color = "#30d158"
        else:
            risk_level = "NORMAL"
            clinical_action = "Vital parameters within stable physiological baseline."
            color = "#30d158"

        return {
            "news2_score": news2_score,
            "risk_level": risk_level,
            "clinical_action": clinical_action,
            "color": color,
            "alerts": alerts,
            "breakdown": breakdown,
            "recorded_vitals": {
                "sbp": sbp,
                "dbp": dbp,
                "hr": hr,
                "rr": rr,
                "spo2": spo2,
                "temp": temp,
                "glucose": glucose
            }
        }

    def _to_float(self, val: Any) -> Optional[float]:
        if val is None or val == "":
            return None
        try:
            return float(val)
        except (ValueError, TypeError):
            return None
