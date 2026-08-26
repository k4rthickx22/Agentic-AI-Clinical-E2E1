# Dataset and Local Clinical Model Architecture Audit

**Status**: Verified & Deterministic  
**Phase**: Phase 6 Production Hardening & Resilience  
**Authoritative Scope**: Local ML and Deterministic Safety Subsystems  

---

## 1. Executive Summary

This document provides a comprehensive inventory, architectural specification, training trace, and runtime execution profile of all local datasets, models, and rule-based knowledge bases in the **Agentic-AI-Clinical-E2E1** repository.

In alignment with the core architectural principle:
> **Deterministic and local clinical intelligence components are authoritative for patient safety.** External LLM providers provide natural language parsing and diagnostic hypothesis exploration; they NEVER bypass local safety gates or fabricate unsupported diagnoses.

---

## 2. Dataset Inventory & Classification

| File Path | Format | Size | Records / Elements | Primary Purpose | Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `backend/data/patient_training_deep.csv` | CSV | 377.7 KB | 3,379 rows | Disease-symptom pairs, multi-lingual idioms, ICD-10 codes | **Training-time** for `disease_model.pkl` |
| `backend/data/drugs.csv` | CSV | 37.6 KB | 153 drug records | Drug formulary: classes, age ceilings, allergy tags, interactions | **Runtime Knowledge Base & Safety Engine** |
| `backend/data/treatments.json` | JSON | 68.3 KB | 50 clinical protocols | Standardized treatment guidelines, dosage, lifestyle, red flags | **Runtime Knowledge Base & Gatekeeper** |
| `backend/data/disease_symptoms.json` | JSON | ~45 KB | 45 diseases | Controlled vocabulary of symptoms per disease category | **Runtime Validation & Symptom Normalization** |

### 2.1 Detailed Dataset Specifications

#### `patient_training_deep.csv`
- **Columns**: `symptoms`, `disease`, `icd10_code`, `data_source`
- **Number of Classes**: 45+ distinct acute and chronic pathologies (e.g., Tension Headache, Dengue Fever, Migraine, Acid Reflux, Asthma, Costochondritis).
- **Quality & Preprocessing**: Cleaned of COVID-19/coronavirus references. Enriched with colloquial, multi-lingual phrases (Tamil/Hindi transliterations), and chest wall / musculoskeletal differentiators.
- **Data Sources**: WHO ICD-10, ICMR Clinical Practice Guidelines, AAFP Guidelines, NICE Guidelines, FDA Approved Drug Labels.

#### `drugs.csv`
- **Columns**: `drug_name`, `disease`, `dosage`, `min_age`, `max_age`, `allergy`, `side_effect_severity`, `effectiveness_score`, `severity_level`, `cause_keywords`, `alternative_drug`, `icd10_code`, `fda_approved`, `who_essential_medicine`, `drug_class`, `mechanism_of_action`, `data_source`
- **Safety Role**: Authoritative source for `DoseSafetyValidator`, `AllergySafetyEngine`, and `ContraindicationAgent`.

#### `treatments.json`
- **Schema per Disease**: `drug`, `dosage`, `duration`, `explanation`, `lifestyle`, `when_to_seek_care`, `icd10_code`, `guideline_citation`, `evidence_level`, `data_sources`
- **Safety Role**: Authoritative protocol lookup for `TreatmentSafetyGate`.

---

## 3. Local Model Audit (`disease_model.pkl`)

### 3.1 Model Architecture & Pipeline
- **File**: `backend/models/disease_model.pkl`
- **Size**: 6.69 MB
- **Serialization Format**: `joblib`
- **Pipeline Components**:
  1. `TfidfVectorizer`:
     - `ngram_range`: (1, 3)
     - `min_df`: 1, `max_df`: 0.95
     - `sublinear_tf`: True
     - `analyzer`: 'word'
  2. `LogisticRegression`:
     - `solver`: `lbfgs`
     - `C`: 6.0
     - `max_iter`: 3000
     - `class_weight`: 'balanced'
     - `predict_proba`: Enabled & Calibrated

### 3.2 Runtime Loading & Call Trace
The local model is loaded and evaluated across the following critical endpoints:
1. `backend/agents/patient_agent.py` (`PatientAgent.predict`):
   - Generates deterministic probability distributions across all 45+ disease classes directly from extracted patient symptoms.
2. `backend/agents/diagnosis_agent.py` (`DiagnosisAgent.diagnose`):
   - Computes local top-5 differential candidates and confidence scores.
3. `backend/main.py` (`/api/health/ready`):
   - Deep liveness & readiness check validates `disease_model.pkl` accessibility, pipeline deserialization, and `predict_proba` capability on every health probe.

### 3.3 Offline Autonomy
If all external network connections, Groq API, and Gemini API are completely offline:
- The local model produces complete differential probability distributions in < 15ms.
- `ClinicalJudge` arbitrates diagnosis using local model weights + rule-based evidence.
- `RedFlagEngine` checks all symptoms against deterministic red-flag trees.
- `TreatmentSafetyGate` validates treatments against `treatments.json` and `drugs.csv`.
- **System operates safely and deterministically in 100% air-gapped/offline mode.**
