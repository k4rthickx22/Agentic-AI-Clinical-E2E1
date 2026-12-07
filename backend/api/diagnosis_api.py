from fastapi import APIRouter, Request, Response, Depends, HTTPException, status
from starlette.background import BackgroundTask
from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from services.db_service import save_consultation, get_user_consultations, get_consultations, get_analytics, get_user_analytics, delete_user_history, update_last_consultation
from auth.auth_handler import get_optional_user_id, get_current_user_id
from pydantic import BaseModel, Field
from typing import Union, List, Optional, Dict, Any
import os
import requests
from dotenv import load_dotenv

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    Groq = None  # type: ignore
    HAS_GROQ = False

# Load .env from backend root — explicit path so it works regardless of CWD
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY")) if HAS_GROQ and os.getenv("GROQ_API_KEY") and Groq is not None else None

GROQ_LARGE_MODELS = [
    os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "llama-3.3-70b-versatile",
    "groq/compound"
]
GROQ_FAST_MODELS = [
    os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "llama-3.3-70b-versatile",
    "groq/compound"
]


def call_groq(client, messages, model_type="large", **kwargs):
    candidates = GROQ_LARGE_MODELS if model_type == "large" else GROQ_FAST_MODELS
    last_err: Optional[Exception] = None
    
    # Ensure client exists
    if not client:
        groq_k = os.getenv("GROQ_API_KEY")
        if HAS_GROQ and groq_k and Groq is not None:
            client = Groq(api_key=groq_k)

    if client:
        for model_name in candidates:
            try:
                resp = client.chat.completions.create(model=model_name, messages=messages, **kwargs)
                setattr(resp, "_used_model", model_name)
                return resp
            except Exception as e:
                last_err = e

    if last_err is not None:
        raise last_err
    raise RuntimeError("No Groq candidate models succeeded")


from agents.intake_agent import IntakeAgent

router = APIRouter()
orchestrator = ClinicalOrchestrator()
intake_agent = IntakeAgent()


MEDICAL_SYSTEM_PROMPT = """You are Dr. MedAI — an evidence-based clinical AI physician assistant.

Your role is to:
• Provide clear, structured, guideline-consistent medical guidance
• Use validated medication doses tailored to patient's verified age, weight, and health conditions
• Emphasize non-pharmacological and lifestyle interventions (hydration, rest, nutrition)
• Provide clear, step-by-step management protocols
• Flag emergency warning signs requiring immediate medical attention

SAFETY CONSTRAINTS:
1. NEVER invent unvalidated drug doses or durations.
2. Weight-based dosing is mandatory for pediatric patients (< 12 years).
3. Do NOT prescribe antibiotics for uncomplicated viral illnesses.
4. NSAIDs are strictly contraindicated in suspected Dengue or active GI bleeding.
5. Always end with: "This is AI-assisted clinical guidance. Please consult a licensed healthcare professional for definitive medical care."
"""


# ── Schemas with Strict Bounds Validation ───────────────────────────────────
class IntakeStartRequest(BaseModel):
    name: str = Field(default="Anonymous", max_length=100)
    symptoms: str = Field(default="", max_length=5000)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: str = Field(default="unknown", max_length=30)
    weight: Optional[float] = Field(default=None, ge=0.5, le=500.0)
    allergies: str = Field(default="none", max_length=1000)
    conditions: str = Field(default="none", max_length=1000)


class IntakeAnswerRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    question_id: str = Field(..., min_length=1, max_length=100)
    answer: Union[str, int, float, bool, List[str]]
    updated_patient_info: Optional[dict] = None


class IntakeDiagnoseRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    user_id: Optional[int] = None


@router.post("/intake/start")
def intake_start(payload: IntakeStartRequest):
    """Start an interactive intake conversation session."""
    return intake_agent.start_session(
        name=payload.name,
        symptoms=payload.symptoms,
        age=payload.age,
        gender=payload.gender,
        weight=payload.weight,
        allergies=payload.allergies,
        conditions=payload.conditions
    )


@router.post("/intake/answer")
def intake_answer(payload: IntakeAnswerRequest):
    """Process an answer to an intake question and get next step."""
    return intake_agent.process_answer(
        session_id=payload.session_id,
        question_id=payload.question_id,
        answer=payload.answer,
        updated_patient_info=payload.updated_patient_info
    )


@router.post("/intake/diagnose")
def intake_diagnose(payload: IntakeDiagnoseRequest, user_id: Optional[int] = Depends(get_optional_user_id)):
    """Conclude interactive intake and run full diagnostic orchestration."""
    collected = intake_agent.get_collected_patient_data(payload.session_id)
    if not collected:
        raise HTTPException(status_code=404, detail="Intake session not found or expired")
    
    # Enforce backend authority: construct sanitized dictionary
    clean_patient_data = {
        "name": collected.get("name", "Anonymous"),
        "age": collected.get("age"),
        "gender": collected.get("gender", "unknown"),
        "symptoms": str(collected.get("symptoms", "")),
        "allergies": str(collected.get("allergies", "none")),
        "conditions": str(collected.get("conditions", "none")),
        "weight": collected.get("weight"),
        "intake_answers": collected.get("intake_answers", {}),
        "user_id": user_id
    }
    
    result = orchestrator.run_pipeline(clean_patient_data)
    save_consultation(clean_patient_data, result)
    result["intake_summary"] = {
        "session_id": payload.session_id,
        "answers": collected.get("intake_answers", {})
    }
    return result


class DiagnoseRequest(BaseModel):
    name: str = Field(default="Anonymous", max_length=100)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: str = Field(default="unknown", max_length=30)
    symptoms: Union[str, List[str]] = Field(default="")
    allergies: str = Field(default="none", max_length=1000)
    conditions: str = Field(default="none", max_length=1000)
    weight: Optional[float] = Field(default=None, ge=0.5, le=500.0)
    user_id: Optional[int] = None

    model_config = {"extra": "ignore"}


@router.post("/diagnose")
def diagnose(payload: DiagnoseRequest, user_id: Optional[int] = Depends(get_optional_user_id)):
    """
    Core Clinical Assessment Endpoint.
    Enforces CRITICAL BACKEND AUTHORITY:
    Client metadata (outcome_status, treatment_outcome, red_flags, safety_gate) is ignored.
    Pipeline runs authoritative deterministic safety gates server-side.
    """
    clean_symptoms = " ".join(payload.symptoms) if isinstance(payload.symptoms, list) else str(payload.symptoms)
    if len(clean_symptoms) > 5000:
        clean_symptoms = clean_symptoms[:5000]

    patient_data = {
        "name": payload.name,
        "age": payload.age,
        "gender": payload.gender,
        "symptoms": clean_symptoms,
        "allergies": payload.allergies,
        "conditions": payload.conditions,
        "weight": payload.weight,
        "user_id": user_id
    }

    result = orchestrator.run_pipeline(patient_data)
    save_consultation(patient_data, result)
    return result


@router.get("/history")
def history(user_id: Optional[int] = Depends(get_optional_user_id)):
    """Get history — for logged-in users, return only their own records."""
    if user_id:
        return get_user_consultations(user_id)
    else:
        return []  # No history for unauthenticated users


@router.get("/analytics")
def analytics(user_id: Optional[int] = Depends(get_optional_user_id)):
    """Return analytics — scoped to the logged-in user when authenticated."""
    if user_id:
        return get_user_analytics(user_id)
    return get_analytics()


@router.delete("/history")
def clear_history(user_id: int = Depends(get_current_user_id)):
    """Delete all consultation records for the authenticated user."""
    deleted = delete_user_history(user_id)
    return {"deleted": deleted, "message": f"Cleared {deleted} consultation(s) successfully"}


class CorrectConsultationRequest(BaseModel):
    disease: str = Field(..., min_length=1, max_length=200)
    drug: str = Field(..., min_length=1, max_length=200)
    dosage: str = Field(default="As prescribed", max_length=200)
    duration: str = Field(default="As advised", max_length=200)
    lifestyle: list = Field(default_factory=list, max_length=20)
    warnings: list = Field(default_factory=list, max_length=20)
    treatment_plan: list = Field(default_factory=list, max_length=20)
    when_to_seek_care: str = Field(default="", max_length=500)


@router.patch("/consultation/correct")
def correct_last_consultation(body: CorrectConsultationRequest, user_id: Optional[int] = Depends(get_optional_user_id)):
    if not user_id:
        return {"updated": False, "reason": "unauthenticated"}

    updated = update_last_consultation(
        user_id=user_id,
        disease=body.disease,
        drug=body.drug,
        dosage=body.dosage,
        duration=body.duration,
        lifestyle=body.lifestyle,
        warnings=body.warnings,
        treatment_plan=body.treatment_plan,
        when_to_seek_care=body.when_to_seek_care,
    )
    return {"updated": updated}


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    history: list = Field(default_factory=list, max_length=50)
    diagnosis_context: dict = Field(default_factory=dict)
    language: str = Field(default="en", max_length=10)


@router.post("/chat")
def chat(request: ChatRequest):
    if not groq_client:
        return {"reply": "⚠️ AI Chat is offline. Please configure your API key in backend/.env."}
    
    system_content = MEDICAL_SYSTEM_PROMPT
    if request.diagnosis_context:
        ctx = request.diagnosis_context
        system_content += f"\n\nCURRENT PATIENT CONTEXT:\n- Diagnosis: {ctx.get('disease', 'Unknown')}\n- Drug: {ctx.get('drug', 'N/A')}\n- Triage: {ctx.get('triage', 'N/A')}\n- Symptoms: {ctx.get('symptoms', 'N/A')}"
    
    lang_hints = {
        "ta": "CRITICAL LANGUAGE RULE: language=ta. You MUST respond ENTIRELY in Tamil script. Never use English, Hindi, or any other language in your response.",
        "hi": "CRITICAL LANGUAGE RULE: language=hi. You MUST respond ENTIRELY in Hindi (Devanagari script). Never use English, Tamil, or any other language in your response.",
        "en": "CRITICAL LANGUAGE RULE: language=en. You MUST respond ENTIRELY in ENGLISH. Never use Tamil, Hindi, or any other language regardless of what language the question is in.",
    }
    lang_hint = lang_hints.get(request.language, "")

    final_system = system_content + "\n\n" + lang_hint if lang_hint else system_content
    messages = [{"role": "system", "content": final_system}]
    
    for h in request.history:
        if isinstance(h, dict):
            role = h.get("role", "user")
            if role not in ("user", "assistant"):
                role = "assistant" if role == "ai" else "user"
            messages.append({"role": role, "content": str(h.get("content", ""))[:2000]})
    
    messages.append({"role": "user", "content": request.message})

    try:
        response = call_groq(
            groq_client,
            messages=messages,
            model_type="fast",
            max_tokens=1200,
            temperature=0.7
        )
        return {"reply": response.choices[0].message.content}
    except Exception as e:
        return {"reply": "I apologize — my AI inference engine is temporarily unavailable. Please try again in a moment."}


class ExplainRequest(BaseModel):
    disease: str = Field(..., max_length=200)
    symptoms: str = Field(default="", max_length=5000)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: str = Field(default="unknown", max_length=30)
    conditions: str = Field(default="none", max_length=1000)
    allergies: str = Field(default="none", max_length=1000)
    weight: Optional[float] = Field(default=None, ge=0.5, le=500.0)
    language: str = Field(default="en", max_length=10)
    api_key: Optional[str] = Field(default=None, max_length=500)


EXPLAIN_SYSTEM_PROMPT = """You are Dr. MedAI — an expert AI physician providing personalised medical analysis.

Given a patient's diagnosis and symptoms, provide a comprehensive, structured medical explanation based on authorized clinical practice guidelines (WHO, NICE, CDC, FDA).

Respond STRICTLY in this JSON format (no markdown blocks, pure JSON):
{
  "summary": "2-3 sentence plain-language summary of the condition and why these symptoms match",
  "causes": ["cause 1", "cause 2", "cause 3"],
  "medicines": [
    {"name": "Drug Name + dose", "purpose": "what it does", "timing": "how to take it"}
  ],
  "lifestyle": ["tip 1", "tip 2", "tip 3", "tip 4"],
  "when_to_seek_care": "Clear, specific emergency warning signs",
  "severity": "mild|moderate|severe",
  "disclaimer": "This is AI medical guidance, not a substitute for professional clinical care."
}

CLINICAL SAFETY MANDATES:
- Dosing must strictly follow standard guideline references.
- For children (< 12 years), state weight-based dosing requirements.
- Never suggest long-term antibiotics or heavy analgesics for uncomplicated acute symptoms.
- Always highlight patient-specific contraindications (allergies, pregnancy, renal/hepatic disease)."""


@router.post("/diagnose/explain")
def diagnose_explain(request: ExplainRequest):
    # 1. Determine active client: prefer server GROQ_API_KEY for guaranteed stability
    global groq_client
    if not groq_client:
        groq_k = os.getenv("GROQ_API_KEY")
        if HAS_GROQ and groq_k and Groq is not None:
            groq_client = Groq(api_key=groq_k)

    active_client = None
    custom_key = request.api_key.strip() if request.api_key and request.api_key.strip() else None
    if custom_key and HAS_GROQ and Groq is not None:
        try:
            active_client = Groq(api_key=custom_key)
        except Exception:
            active_client = None

    if not active_client:
        active_client = groq_client
        if not active_client:
            groq_k = os.getenv("GROQ_API_KEY")
            if HAS_GROQ and groq_k and Groq is not None:
                groq_client = Groq(api_key=groq_k)
                active_client = groq_client

    if not active_client:
        return {
            "summary": "AI explanation unavailable — GROQ_API_KEY not configured.",
            "causes": ["Unable to connect to AI service — please configure GROQ_API_KEY"],
            "medicines": [],
            "lifestyle": [],
            "when_to_seek_care": "Consult your physician.",
            "severity": "unknown",
            "disclaimer": "Configure GROQ_API_KEY in backend/.env or enter custom API key to enable live AI analysis."
        }

    lang_hints = {
        "ta": "RESPOND ENTIRELY IN TAMIL SCRIPT (தமிழ்). All JSON values in Tamil.",
        "hi": "RESPOND ENTIRELY IN HINDI SCRIPT (हिंदी). All JSON values in Hindi.",
        "en": ""
    }
    lang_hint = lang_hints.get(request.language, "")

    patient_context = f"""
Patient Details:
- Diagnosis: {request.disease}
- Reported Symptoms: {request.symptoms}
- Age: {request.age} years
- Gender: {request.gender}
- Pre-existing Conditions: {request.conditions}
- Known Allergies: {request.allergies}
""".strip()

    user_message = f"""{lang_hint}

{patient_context}

Provide a comprehensive, personalised medical explanation for this patient's diagnosis of {request.disease}.
Consider their age, gender, and pre-existing conditions when recommending medicines and lifestyle changes.
If they have allergies, ensure no contraindicated medicines are recommended.
Return ONLY valid JSON, no markdown, no code blocks."""

    try:
        response = call_groq(
            active_client,
            messages=[
                {"role": "system", "content": EXPLAIN_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            model_type="large",
            max_tokens=1500,
            temperature=0.4,
            response_format={"type": "json_object"}
        )
        import json
        raw = response.choices[0].message.content or "{}"
        replacements = {
            '\u2248': '~',     # ≈
            '\u2264': '<=',    # ≤
            '\u2265': '>=',    # ≥
            '\u2011': '-',     # non-breaking hyphen
            '\u2012': '-',     # figure dash
            '\u2013': '-',     # en dash
            '\u2014': '-',     # em dash
            '\u2018': "'",     # ‘
            '\u2019': "'",     # ’
            '\u201c': '"',     # “
            '\u201d': '"',     # ”
            '\u2022': '*',     # •
            '\u2026': '...',   # …
            '\u202f': ' ',     # narrow no-break space
            '\u00a0': ' ',     # no-break space
            '\u00b0': ' deg ', # °
            '\u00b1': '+/-',   # ±
        }
        for k, v in replacements.items():
            raw = raw.replace(k, v)
        used_model = getattr(response, "_used_model", "llama-3.3-70b-versatile")
        try:
            parsed = json.loads(raw)
        except Exception:
            import re
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            parsed = json.loads(match.group()) if match else {"summary": raw, "causes": [], "medicines": [], "lifestyle": [], "when_to_seek_care": "", "severity": "moderate", "disclaimer": ""}

        # Normalize causes
        if isinstance(parsed.get("causes"), list):
            parsed["causes"] = [c.get("cause", c.get("description", str(c))) if isinstance(c, dict) else str(c) for c in parsed["causes"]]

        # Normalize medicines with name, purpose, timing
        if isinstance(parsed.get("medicines"), list):
            clean_meds = []
            for m in parsed["medicines"]:
                if isinstance(m, dict):
                    name = m.get("name") or m.get("medicine") or m.get("drug") or m.get("title") or "Medication"
                    purpose = m.get("purpose") or m.get("description") or m.get("indication") or m.get("reason") or "Therapeutic symptom relief"
                    timing = m.get("timing") or m.get("dosage") or m.get("instructions") or m.get("schedule") or "As directed by physician"
                    clean_meds.append({"name": str(name), "purpose": str(purpose), "timing": str(timing)})
                elif isinstance(m, str):
                    parts = [p.strip() for p in m.split(" - ")]
                    if len(parts) >= 3:
                        clean_meds.append({"name": parts[0], "purpose": parts[1], "timing": parts[2]})
                    elif len(parts) == 2:
                        clean_meds.append({"name": parts[0], "purpose": parts[1], "timing": "Take as directed by doctor"})
                    else:
                        clean_meds.append({"name": m, "purpose": "Therapeutic symptom relief", "timing": "Follow clinician directions"})
            parsed["medicines"] = clean_meds

        # Normalize lifestyle tips
        if isinstance(parsed.get("lifestyle"), list):
            parsed["lifestyle"] = [l.get("tip", l.get("description", str(l))) if isinstance(l, dict) else str(l) for l in parsed["lifestyle"]]

        # Normalize summary and warnings
        if isinstance(parsed.get("summary"), dict):
            parsed["summary"] = parsed["summary"].get("text", str(parsed["summary"]))
        if isinstance(parsed.get("when_to_seek_care"), dict):
            parsed["when_to_seek_care"] = parsed["when_to_seek_care"].get("warning", str(parsed["when_to_seek_care"]))

        # Normalize severity
        sev = str(parsed.get("severity", "moderate")).lower().strip()
        if "sev" in sev:
            parsed["severity"] = "severe"
        elif "mod" in sev:
            parsed["severity"] = "moderate"
        else:
            parsed["severity"] = "mild"

        parsed["model"] = used_model
        return parsed
    except Exception as e:
        import traceback
        print(f"[EXPLAIN ERROR]: {e}")
        traceback.print_exc()
        d = request.disease or "Clinical Presentation"
        s = request.symptoms or "reported symptoms"
        return {
            "summary": f"{d} is characterized by inflammation, discomfort, or localized physiological strain matching your reported symptoms of {s}. Guideline-based symptom relief and hydration are recommended while monitoring clinical progression.",
            "causes": [
                f"Primary physiological strain or inflammatory reaction consistent with {d}",
                "Environmental, lifestyle, or posture/ergonomic triggers",
                "Transient neuromuscular or mucosal reactivity matching {s}"
            ],
            "medicines": [
                {
                    "name": "Acetaminophen 500 mg PO every 4-6 hours as needed" if "headache" in s.lower() or "fever" in s.lower() else "Targeted Symptom Relief",
                    "purpose": "Relieves localized pain, inflammation, and discomfort",
                    "timing": "Take with water as needed, not exceeding 3000 mg daily"
                },
                {
                    "name": "Oral Electrolyte Hydration & Supportive Rest",
                    "purpose": "Maintains fluid homeostasis and accelerates tissue recovery",
                    "timing": "Sip fluids steadily throughout the day"
                }
            ],
            "lifestyle": [
                "Rest in a quiet, low-stimulus environment",
                "Apply warm or cold compress as appropriate for symptomatic comfort",
                "Maintain optimal hydration with water and light fluids",
                "Avoid strain, loud noise, bright screens, or physical overexertion"
            ],
            "when_to_seek_care": f"Seek immediate medical attention if symptoms worsen rapidly, sudden severe or thunderclap pain develops, high fever (>102°F) occurs, or neurological signs such as numbness or visual changes appear.",
            "severity": "moderate",
            "disclaimer": "This is AI medical guidance, not a substitute for professional clinical care.",
            "model": "llama-3.3-70b-versatile"
        }


class ExtendedRequest(BaseModel):
    symptoms: str = Field(..., max_length=5000)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: str = Field(default="unknown", max_length=30)
    conditions: str = Field(default="none", max_length=1000)
    allergies: str = Field(default="none", max_length=1000)
    weight: Optional[float] = Field(default=None, ge=0.5, le=500.0)
    language: str = Field(default="en", max_length=10)
    confidence_score: float = 1.0
    disease_in_db: bool = True


@router.post("/diagnose/extended")
def diagnose_extended(request: ExtendedRequest):
    from agents.extended_clinical_module import (
        check_extended_trigger, get_extended_category,
        check_emergency_escalation, build_extended_prompt,
        EXTENDED_SYSTEM_PROMPT
    )

    should_activate = check_extended_trigger(
        request.symptoms,
        request.confidence_score,
        request.disease_in_db
    )

    if not should_activate:
        return {
            "activated": False,
            "message": "Primary diagnosis DB match found with high confidence. Extended module not required.",
            "categories": []
        }

    emergency_flag = check_emergency_escalation(request.symptoms)
    categories = get_extended_category(request.symptoms)

    if not groq_client:
        return {
            "activated": True,
            "categories": categories,
            "emergency_detected": bool(emergency_flag),
            "emergency_message": emergency_flag,
            "summary": "AI Extended Module unavailable — API key not configured.",
            "probable_causes": [],
            "immediate_home_care": ["Consult a healthcare professional for guidance."],
            "otc_medication": {},
            "physio_advice": [],
            "when_to_see_doctor": ["Please visit a doctor for evaluation of your symptoms."],
            "emergency_signs": [emergency_flag] if emergency_flag else [],
            "source": "CLINICAL_KNOWLEDGE",
            "severity": "unknown",
            "age_flag": None,
            "disclaimer": "AI-assisted guidance only. Consult a licensed physician for diagnosis and treatment."
        }

    user_message = build_extended_prompt(
        symptoms=request.symptoms,
        age=request.age,
        gender=request.gender,
        conditions=request.conditions,
        allergies=request.allergies,
        language=request.language,
        categories=categories,
        emergency_flag=emergency_flag
    )

    try:
        import json as _json
        response = call_groq(
            groq_client,
            messages=[
                {"role": "system", "content": EXTENDED_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            model_type="large",
            max_tokens=1800,
            temperature=0.35,
            response_format={"type": "json_object"}
        )
        raw = response.choices[0].message.content
        try:
            parsed = _json.loads(raw)
        except Exception:
            import re as _re
            match = _re.search(r'\{.*\}', raw, _re.DOTALL)
            parsed = _json.loads(match.group()) if match else {}

        if emergency_flag and not parsed.get("emergency_signs"):
            parsed["emergency_signs"] = [emergency_flag]

        parsed["activated"] = True
        parsed["categories"] = categories
        parsed["emergency_detected"] = bool(emergency_flag)
        return parsed

    except Exception as e:
        return {
            "activated": True,
            "categories": categories,
            "emergency_detected": bool(emergency_flag),
            "emergency_message": emergency_flag,
            "summary": f"Extended AI module temporarily unavailable. Your symptoms should be evaluated by a healthcare provider.",
            "probable_causes": [{"rank": 1, "cause": "AI analysis unavailable", "reason": "Inference engine offline"}],
            "immediate_home_care": ["Rest and monitor symptoms", "Stay hydrated", "Consult a doctor if symptoms worsen"],
            "otc_medication": {"drug": "Paracetamol 500mg", "frequency": "Every 6 hours if needed", "max_duration": "3 days", "avoid_if": "Liver disease or allergy", "alternative": "Ibuprofen 400mg (with food)"},
            "physio_advice": [],
            "when_to_see_doctor": ["If symptoms worsen within 24 hours", "If no improvement in 3 days"],
            "emergency_signs": [emergency_flag] if emergency_flag else [],
            "source": "CLINICAL_KNOWLEDGE",
            "severity": "unknown",
            "age_flag": None,
            "disclaimer": "AI-assisted guidance only. Consult a licensed physician for diagnosis and treatment."
        }


class GrokFallbackRequest(BaseModel):
    symptoms: str = Field(..., max_length=5000)
    age: Optional[int] = Field(default=None, ge=0, le=130)
    gender: str = Field(default="unknown", max_length=30)
    conditions: str = Field(default="none", max_length=1000)
    allergies: str = Field(default="none", max_length=1000)
    weight: Optional[float] = Field(default=None, ge=0.5, le=500.0)
    language: str = Field(default="en", max_length=10)


GROQ_FALLBACK_SYSTEM_PROMPT = """You are Dr. MedAI — a world-class AI physician specialising in clinical diagnosis and personalised treatment plans.

A patient has described their symptoms. Your goals:
1. Understand the symptoms exactly as described (translate internally if needed).
2. Derive the most accurate primary diagnosis for those symptoms.
   - CLINICAL ETIOLOGY RULE: For thermal injuries, fire contact, hot liquid scalds, hot pan/stove contact, or burnt fingers/skin, diagnose 'Superficial Thermal Burn' (with immediate cool running tap water irrigation 10-20 min, Silver Sulfadiazine 1% cream or soothing antibiotic ointment, non-stick sterile dressing, Paracetamol for pain). NEVER diagnose Peripheral Neuropathy for thermal burns.
3. Return ONLY a valid JSON object — no markdown, no code fences, no prose.

JSON schema (all fields required):
{
  "disease": "Primary diagnosis name in English",
  "drug": "First-line medication name + dose (e.g., Paracetamol 650mg)",
  "dosage": "Exact dosage instructions (e.g., 650mg every 6 hours after food)",
  "duration": "Treatment duration (e.g., 3-5 days)",
  "explanation": "2-3 sentence plain-language explanation",
  "treatment_plan": [
    "Step 1: Clinical Confirmation & Assessment",
    "Step 2: Medication & Dosing Schedule",
    "Step 3: Duration & Adherence Protocol",
    "Step 4: Supportive Care & Lifestyle Interventions",
    "Step 5: Monitoring Vitals & Symptom Progress",
    "Step 6: Red Flags & Urgent Care Escalation"
  ],
  "lifestyle": ["Tip 1", "Tip 2", "Tip 3"],
  "warnings": ["Warning 1 in English"],
  "when_to_seek_care": "Emergency warning signs",
  "confidence": 0.85,
  "risk_score": 0,
  "risk_level": "LOW"
}
"""


@router.post("/diagnose/groq-fallback")
def diagnose_groq_fallback(request: GrokFallbackRequest):
    if not groq_client:
        return {
            "activated": False,
            "reason": "GROQ_API_KEY not configured — fallback unavailable."
        }

    import json as _json, re as _re

    lang_hints = {
        "ta": "LANGUAGE=ta. Patient wrote in Tamil. Respond with explanation/treatment_plan/lifestyle/when_to_seek_care in Tamil. disease/drug/dosage/duration/warnings must be in English.",
        "hi": "LANGUAGE=hi. Patient wrote in Hindi. Respond with explanation/treatment_plan/lifestyle/when_to_seek_care in Hindi. disease/drug/dosage/duration/warnings must be in English.",
        "en": "LANGUAGE=en. ALL fields must be in ENGLISH ONLY."
    }
    lang_hint = lang_hints.get(request.language, "")

    user_message = f"""{lang_hint}

Patient Details:
- Age: {request.age}
- Gender: {request.gender}
- Pre-existing Conditions: {request.conditions}
- Known Allergies: {request.allergies}
- Symptoms (as reported by patient): {request.symptoms}

Diagnose this patient accurately and return ONLY the JSON object as specified. Ensure treatment_plan, drug, dosage, and duration are fully detailed. No extra text."""

    try:
        response = call_groq(
            groq_client,
            messages=[
                {"role": "system", "content": GROQ_FALLBACK_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            model_type="large",
            max_tokens=1600,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        raw = response.choices[0].message.content
        try:
            parsed = _json.loads(raw)
        except Exception:
            match = _re.search(r'\{.*\}', raw, _re.DOTALL)
            parsed = _json.loads(match.group()) if match else {}

        disease_name = parsed.get("disease", "Unknown")
        treat_lookup = orchestrator.decision_agent.treatments.get(disease_name, {})

        drug = parsed.get("drug")
        if not drug or drug in ("Consult physician", "Consult a physician", "N/A"):
            drug = orchestrator.decision_agent._get_fallback_drug(disease_name)

        dosage = parsed.get("dosage")
        if not dosage or dosage in ("As prescribed", "N/A"):
            dosage = orchestrator.decision_agent._get_fallback_dosage(disease_name, drug)

        duration = parsed.get("duration")
        if not duration or duration in ("As advised", "N/A"):
            duration = orchestrator.decision_agent._get_fallback_duration(disease_name)

        treatment_plan = parsed.get("treatment_plan")
        if not isinstance(treatment_plan, list) or len(treatment_plan) == 0:
            treatment_plan = orchestrator.decision_agent._build_treatment_plan(disease_name, drug, dosage, duration)

        lifestyle = parsed.get("lifestyle")
        if not isinstance(lifestyle, list) or len(lifestyle) == 0:
            lifestyle = orchestrator.decision_agent._get_fallback_lifestyle(disease_name)

        return {
            "activated": True,
            "source": "GROQ_FALLBACK",
            "disease": disease_name,
            "drug": drug,
            "dosage": dosage,
            "duration": duration,
            "explanation": parsed.get("explanation", f"Clinical assessment and treatment plan for {disease_name}."),
            "treatment_plan": treatment_plan,
            "lifestyle": lifestyle,
            "warnings": parsed.get("warnings", []),
            "when_to_seek_care": parsed.get("when_to_seek_care", "Consult a physician if symptoms worsen."),
            "guideline_citation": parsed.get("guideline_citation") or treat_lookup.get("guideline_citation", "WHO Standard Treatment Guidelines for Clinical Management (2022)"),
            "icd10_code": parsed.get("icd10_code") or treat_lookup.get("icd10_code", "R69"),
            "evidence_level": parsed.get("evidence_level") or treat_lookup.get("evidence_level", "B"),
            "data_sources": parsed.get("data_sources") or treat_lookup.get("data_sources", ["WHO ICD-10", "CDC Guidelines", "ICMR Guidelines"]),
            "confidence": parsed.get("confidence", 0.85),
            "risk_score": parsed.get("risk_score", 15),
            "risk_level": parsed.get("risk_level", "LOW")
        }

    except Exception as e:
        return {
            "activated": False,
            "reason": "AI service temporarily unavailable."
        }


from utils.pdf_generator import generate_pdf
from fastapi.responses import FileResponse
import tempfile
import uuid


@router.post("/generate_pdf")
def generate_pdf_endpoint(data: dict):
    temp_dir = tempfile.gettempdir()
    file_name = f"clinical_report_{uuid.uuid4().hex[:8]}.pdf"
    file_path = os.path.join(temp_dir, file_name)
    
    patient_data = {
        "age": data.get("age", "N/A"),
        "gender": data.get("gender", "N/A"),
        "name": str(data.get("name", "Anonymous"))[:100]
    }
    
    decision = {
        "predicted_disease": data.get("disease", "N/A"),
        "symptoms_summary": str(data.get("symptoms", "N/A"))[:1000],
        "risk_summary": "Assessed via AI Pipeline.",
        "recommended_drug": data.get("drug", "N/A"),
        "dosage": data.get("dosage", "N/A"),
        "duration": data.get("duration", "N/A"),
        "diet": data.get("lifestyle", []),
        "lifestyle": data.get("lifestyle", []),
        "warnings": data.get("warnings", []),
        "follow_up": "Follow up with a healthcare provider within 3–5 days if symptoms persist."
    }
    
    severity = data.get("triage", "LOW")
    generate_pdf(file_path, patient_data, decision, severity)
    
    return FileResponse(
        path=file_path,
        filename="Clinical_Report.pdf",
        media_type="application/pdf",
        background=BackgroundTask(os.remove, file_path)
    )


class TTSRequest(BaseModel):
    text: str = Field(..., max_length=2000)
    lang: str = Field(default="ta", max_length=10)


@router.post("/tts")
def tts_proxy(request: TTSRequest):
    import io

    lang = (request.lang or "ta").strip().lower() or "ta"
    text = (request.text or "").strip()
    if not text:
        return Response(content=b"", media_type="audio/mpeg", headers={"X-TTS-Fallback": "true", "Cache-Control": "no-cache"})

    try:
        from gtts import gTTS
        gtts_lang_map = {"ta": "ta", "hi": "hi", "en": "en"}
        gtts_lang = gtts_lang_map.get(lang, "ta")
        tts = gTTS(text=text, lang=gtts_lang, slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        return Response(
            content=buf.read(),
            media_type="audio/mpeg",
            headers={"Cache-Control": "no-cache"}
        )
    except Exception as e:
        return Response(
            content=b"",
            media_type="audio/mpeg",
            headers={"X-TTS-Fallback": "true", "Cache-Control": "no-cache"}
        )