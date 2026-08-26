"""
LLMProvider — Phase 6 Centralized, Fault-Tolerant Hybrid Multi-Provider Client.

Primary: Groq (using verified active organization models: openai/gpt-oss-120b, openai/gpt-oss-20b, groq/compound, qwen/qwen3.8-27b)
Fallback: Gemini (using active model: gemini-3.6-flash, gemini-flash-latest)

Guarantees:
1. Multi-tier provider fallback (Groq -> Gemini -> None).
2. Rate-limit & error resilience.
3. Strict JSON formatting and validation.
4. If both providers fail, returns None — triggering local statistical TF-IDF ML model and deterministic safety gates.
5. NEVER exposes API keys in exceptions, logs, or error strings.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
import requests
from dotenv import load_dotenv

load_dotenv()
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)

logger = logging.getLogger("llm_provider")


class LLMProvider:
    """Centralized, resilient LLM provider with primary/fallback routing."""

    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

        self.primary_provider = os.getenv("LLM_PROVIDER_PRIMARY", "groq").lower()
        self.fallback_provider = os.getenv("LLM_PROVIDER_FALLBACK", "gemini").lower()

        # Prioritized list of active working models
        configured_groq = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self.groq_models: List[str] = [
            configured_groq,
            "openai/gpt-oss-20b",
            "groq/compound",
            "qwen/qwen3.8-27b",
            "llama-3.1-8b-instant"
        ]
        # Deduplicate while preserving order
        self.groq_models = list(dict.fromkeys(self.groq_models))

        configured_gemini = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
        self.gemini_models: List[str] = [
            configured_gemini,
            "gemini-flash-latest",
            "gemini-2.5-flash"
        ]
        self.gemini_models = list(dict.fromkeys(self.gemini_models))

        self.groq_client = None
        if self.groq_key:
            try:
                from groq import Groq
                self.groq_client = Groq(api_key=self.groq_key)
            except Exception as e:
                logger.warning(f"Groq client initialization warning: {type(e).__name__}")

    def generate_json(
        self,
        prompt: str,
        system_prompt: str = "You are a clinical reasoning assistant. Output strict JSON only."
    ) -> Optional[Dict[str, Any]]:
        """
        Executes structured JSON completion with multi-provider fallback.
        Returns parsed dictionary or None if all providers are unavailable.
        """
        if self.primary_provider == "groq":
            res = self._call_groq_json(prompt, system_prompt)
            if res is not None:
                return res
            # Fallback to Gemini
            return self._call_gemini_json(prompt, system_prompt)

        elif self.primary_provider == "gemini":
            res = self._call_gemini_json(prompt, system_prompt)
            if res is not None:
                return res
            # Fallback to Groq
            return self._call_groq_json(prompt, system_prompt)

        # Default fallback attempt
        res = self._call_groq_json(prompt, system_prompt)
        if res is not None:
            return res
        return self._call_gemini_json(prompt, system_prompt)

    def _call_groq_json(self, prompt: str, system_prompt: str) -> Optional[Dict[str, Any]]:
        if not self.groq_client:
            return None

        for m in self.groq_models:
            try:
                response = self.groq_client.chat.completions.create(
                    model=m,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=600,
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                raw_text = response.choices[0].message.content.strip()
                parsed = json.loads(raw_text)
                parsed["_llm_source"] = f"groq:{m}"
                return parsed
            except Exception as e:
                logger.debug(f"Groq model '{m}' attempt failed: {type(e).__name__}")
                continue
        return None

    def _call_gemini_json(self, prompt: str, system_prompt: str) -> Optional[Dict[str, Any]]:
        if not self.gemini_key:
            return None

        for gm in self.gemini_models:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={self.gemini_key}"
                payload = {
                    "contents": [{"parts": [{"text": f"{system_prompt}\n\n{prompt}"}]}],
                    "generationConfig": {"temperature": 0.1, "maxOutputTokens": 600}
                }
                r = requests.post(url, json=payload, timeout=12)
                if r.status_code == 200:
                    text = r.json()['candidates'][0]['content']['parts'][0]['text'].strip()
                    if text.startswith("```json"):
                        text = text[7:]
                    if text.startswith("```"):
                        text = text[3:]
                    if text.endswith("```"):
                        text = text[:-3]
                    parsed = json.loads(text.strip())
                    parsed["_llm_source"] = f"gemini:{gm}"
                    return parsed
            except Exception as e:
                logger.debug(f"Gemini model '{gm}' attempt failed: {type(e).__name__}")
                continue
        return None


# Global singleton instance
llm_provider = LLMProvider()
