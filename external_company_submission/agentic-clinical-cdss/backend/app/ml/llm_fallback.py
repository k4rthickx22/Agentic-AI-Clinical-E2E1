"""
LLaMA-based fallback via the Groq API. Only invoked when the local
classifier's confidence (P_max) falls below the configured threshold
(tau = 0.35). Used strictly for *additional contextual reasoning* about
which known disease label best fits an uncertain symptom description --
it never produces free-form treatment or dosage information itself.
"""
import json
import os
from typing import List, Optional

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

_client: Optional[Groq] = None
if GROQ_API_KEY:
    _client = Groq(api_key=GROQ_API_KEY)


def is_available() -> bool:
    return _client is not None


def llm_reason_over_candidates(
    symptom_text: str,
    candidate_labels: List[str],
    age: Optional[int] = None,
    gender: Optional[str] = None,
) -> dict:
    """
    Asks the LLM to pick the best-fitting disease *from the known label
    set only* (it is not allowed to invent new disease names, since
    downstream treatment/drug lookups depend on the label existing in
    the structured repositories). Falls back gracefully if the API key
    is not configured or the call fails.

    Returns:
        {
          "used": bool,
          "predicted_disease": str | None,
          "reasoning": str | None,
          "error": str | None
        }
    """
    if not is_available():
        return {
            "used": False,
            "predicted_disease": None,
            "reasoning": None,
            "error": "GROQ_API_KEY not configured; skipped LLM fallback.",
        }

    system_prompt = (
        "You are a clinical triage reasoning assistant embedded inside a larger "
        "decision-support pipeline. You do NOT prescribe medication and you do NOT "
        "produce a final diagnosis by yourself -- your only job is to pick the single "
        "most plausible condition, from the CANDIDATE LIST provided, that matches the "
        "patient's symptom description. You must choose one label EXACTLY as it appears "
        "in the candidate list, or return \"UNCERTAIN\" if none fit. "
        "Respond ONLY with strict JSON: {\"predicted_disease\": \"<label or UNCERTAIN>\", "
        "\"reasoning\": \"<one or two sentence rationale>\"}"
    )

    user_prompt = (
        f"Patient symptom description: {symptom_text}\n"
        f"Age: {age if age is not None else 'unknown'}\n"
        f"Gender: {gender if gender is not None else 'unknown'}\n"
        f"Candidate conditions (choose exactly one, verbatim, or UNCERTAIN): {json.dumps(candidate_labels)}"
    )

    try:
        completion = _client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=300,
        )
        raw = completion.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        parsed = json.loads(raw)

        predicted = parsed.get("predicted_disease")
        if predicted not in candidate_labels:
            predicted = None  # guard against hallucinated labels

        return {
            "used": True,
            "predicted_disease": predicted,
            "reasoning": parsed.get("reasoning"),
            "error": None,
        }
    except Exception as e:  # noqa: BLE001
        return {
            "used": True,
            "predicted_disease": None,
            "reasoning": None,
            "error": f"LLM fallback failed: {e}",
        }
