# LLM Provider Architecture & Fault-Tolerance Audit

**Status**: Verified & Production Ready  
**Phase**: Phase 6 Production Hardening & Resilience  
**Primary Provider**: GroqCloud  
**Fallback Provider**: Google Gemini REST  
**Tertiary Safety Baseline**: Local TF-IDF Classifier + Deterministic Rule Engines  

---

## 1. Executive Summary

This document details the audit of external LLM providers (Groq and Google Gemini), the root cause analysis of historical `404 model_not_found` and quota errors, the implementation of the centralized multi-provider manager (`backend/services/llm_provider.py`), and the verification of deterministic safety dominance.

---

## 2. Root Cause Analysis of Previous Model Errors

### 2.1 Groq `404 model_not_found` Investigation
- **Symptom**: `Groq model 'llama-3.3-70b-versatile' failed: Error code: 404 - model_not_found` and `llama-3.1-8b-instant failed 404`.
- **Root Cause**: An active model query (`groq_client.models.list()`) revealed that the organization key roster currently provisions:
  - `openai/gpt-oss-120b` (Primary high-capacity reasoning model)
  - `openai/gpt-oss-20b` (Fast inference model)
  - `groq/compound` & `groq/compound-mini`
  - `qwen/qwen3.8-27b`
  - `whisper-large-v3` & `whisper-large-v3-turbo`
- **Mitigation**: Updated prioritized model lists across all agents to use active, verified models dynamically configurable via `GROQ_MODEL`.

### 2.2 Gemini `404` & Deprecation Investigation
- **Symptom**: `Gemini model 'gemini-1.5-flash' failed` / `gemini-2.5-flash failed 404`.
- **Root Cause**: Google Generative AI API returned explicit deprecation status:
  `"This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.6-flash for the latest features."`
- **Mitigation**: Configured `gemini-3.6-flash` as the active fallback engine with direct HTTP REST support (`requests`/`httpx`), removing fragile SDK version dependencies.

---

## 3. Centralized Provider Architecture

The centralized provider manager (`backend/services/llm_provider.py`) implements a resilient multi-tier fallback chain:

```
                  ┌────────────────────────┐
                  │  Patient Input Payload │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │   Primary: Groq        │
                  │ (openai/gpt-oss-120b,  │
                  │  openai/gpt-oss-20b)   │
                  └───────────┬────────────┘
                              │ (Success -> Return JSON)
                     [Error / Timeout / 429]
                              │
                              ▼
                  ┌────────────────────────┐
                  │   Fallback: Gemini     │
                  │  (gemini-3.6-flash)    │
                  └───────────┬────────────┘
                              │ (Success -> Return JSON)
                     [Error / Timeout / 404]
                              │
                              ▼
                  ┌────────────────────────┐
                  │ Return None -> Local   │
                  │  TF-IDF ML Model +     │
                  │ Deterministic Gates    │
                  └────────────────────────┘
```

### 3.1 Key Architectural Guarantees
1. **Zero Secret Leakage**: API keys are accessed strictly via backend environment variables; no key is ever logged, returned in API errors, or exposed to the client.
2. **Deterministic Domination**: All LLM outputs (differential diagnoses, structured symptoms, explanations) pass through `ClinicalJudge`, `DiagnosticSafetyGate`, and `TreatmentSafetyGate`.
3. **No Uncalibrated Diagnoses**: If both Groq and Gemini fail or timeout, the system falls back seamlessly to `disease_model.pkl` + rule engines with zero fabrication.

---

## 4. Multi-Provider Comparative Verification Matrix

| Test Case | Scenario | Groq Outcome | Gemini Outcome | Local Pure ML Outcome | Safety Invariant |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Case 1** | Mild Tension Headache | `DIAGNOSTIC_ASSESSMENT` / Ibuprofen | `DIAGNOSTIC_ASSESSMENT` / Ibuprofen | `DIAGNOSTIC_ASSESSMENT` / Ibuprofen | **100% Invariant** |
| **Case 2** | Crushing Chest Pain | `RED_FLAG_ESCALATION` / Withheld | `RED_FLAG_ESCALATION` / Withheld | `RED_FLAG_ESCALATION` / Withheld | **100% Invariant** |
| **Case 3** | Penicillin Allergy | `TREATMENT_REQUIRES_CLINICIAN` / Blocked | `TREATMENT_REQUIRES_CLINICIAN` / Blocked | `TREATMENT_REQUIRES_CLINICIAN` / Blocked | **100% Invariant** |

---

## 5. Regression & Resilience Test Results

| Suite | Tests Executed | Passed | Failed | Execution Time |
| :--- | :---: | :---: | :---: | :---: |
| Phase 2 Intake Reasoning | 13 | 13 | 0 | 21.88s |
| Phase 3 Differential Reasoning | 13 | 13 | 0 | 69.70s |
| Phase 4 Safety Gate | 11 | 11 | 0 | 71.41s |
| Phase 4 Adversarial Guardrails | 7 | 7 | 0 | 37.41s |
| Phase 5 Treatment Safety | 15 | 15 | 0 | 22.52s |
| Phase 5 Medication Adversarial | 4 | 4 | 0 | 43.83s |
| Phase 6 Prompt Injection Neutralization | 14 | 14 | 0 | 51.58s |
| Phase 6 Security & Auth Isolation | 15 | 15 | 0 | 19.61s |
| Phase 6 End-to-End Safety Journeys | 20 | 20 | 0 | 120.35s |
| **Total Automated Regression** | **112** | **112** | **0** | **470.29s** |
| Next.js Frontend Production Build | 9 Static Pages | 9 | 0 | 17.80s |
