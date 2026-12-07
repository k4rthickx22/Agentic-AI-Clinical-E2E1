"""
Translates a finished clinical summary (already safety-validated, in
English) into Tamil or Hindi for display/TTS. This is presentation-only:
translation never runs before the safety/diagnosis pipeline and never
changes clinical content, it only renders the same approved text in
another language.
"""
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

LANG_NAMES = {"en": "English", "ta": "Tamil", "hi": "Hindi"}


def translate_text(text: str, target_lang: str) -> dict:
    """Returns {"text": str, "translated": bool, "error": str|None}."""
    if target_lang == "en" or not text:
        return {"text": text, "translated": False, "error": None}

    if _client is None:
        return {"text": text, "translated": False, "error": "GROQ_API_KEY not configured; returning English text."}

    lang_name = LANG_NAMES.get(target_lang, target_lang)
    try:
        completion = _client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Translate the given clinical patient-facing text into {lang_name}. "
                        "Keep drug names, dosages, and numbers unchanged. Preserve the tone "
                        "(clear, reassuring, factual). Output ONLY the translated text, nothing else."
                    ),
                },
                {"role": "user", "content": text},
            ],
            temperature=0.1,
            max_tokens=600,
        )
        translated = completion.choices[0].message.content.strip()
        return {"text": translated, "translated": True, "error": None}
    except Exception as e:  # noqa: BLE001
        return {"text": text, "translated": False, "error": f"Translation failed: {e}"}
