"""
LLMProvider — Centralized, Fault-Tolerant Groq LLM Client.

Primary: Groq (using verified active organization models: openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b)

Guarantees:
1. Pure Groq architecture with automatic model failover.
2. Rate-limit & error resilience.
3. Strict JSON formatting and validation.
4. If Groq encounters temporary issues, returns None — triggering local statistical TF-IDF ML model and deterministic safety gates.
5. NEVER exposes API keys in exceptions, logs, or error strings.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=_env_path, override=True)

logger = logging.getLogger("llm_provider")


class LLMProvider:
    """Centralized, resilient Groq LLM provider with model failover."""

    def __init__(self):
        self._init_client()

    def _init_client(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        configured_groq = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self.groq_models: List[str] = [
            configured_groq,
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b",
            "groq/compound",
            "groq/compound-mini"
        ]
        self.groq_models = list(dict.fromkeys(self.groq_models))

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
        Executes structured JSON completion via Groq with multi-model failover.
        Returns parsed dictionary or None if all models fail.
        """
        if not self.groq_client:
            self._init_client()
        return self._call_groq_json(prompt, system_prompt)

    def _call_groq_json(self, prompt: str, system_prompt: str) -> Optional[Dict[str, Any]]:
        if not self.groq_client:
            self._init_client()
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
                    max_tokens=800,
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


# Global singleton instance
llm_provider = LLMProvider()

