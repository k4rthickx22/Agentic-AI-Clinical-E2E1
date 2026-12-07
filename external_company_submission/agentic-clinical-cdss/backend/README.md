# Agentic AI Clinical Decision Support System — Backend

Working FastAPI implementation of the 10-stage multi-agent pipeline from the paper,
trained on your real datasets (`patient_training_deep.csv`, `drugs.csv`, `treatments.json`,
`clinical_scope.json`, `homecare_conditions.json`).

## 1. Setup

```bash
cd cdss-backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # fill in GROQ_API_KEY + JWT_SECRET_KEY
```

## 2. Train the classifier (run once, or whenever the dataset changes)

```bash
python -m app.ml.train_classifier
```

This trains sublinear TF-IDF + class-balanced Logistic Regression (C=5.0, L-BFGS),
runs 5-fold CV against Naive Bayes / Random Forest / Linear SVM baselines, and saves:
- `app/models_store/classifier.joblib`
- `app/models_store/metrics.json` (use these numbers in your report/PPT — they're
  real, measured on your actual dataset, not fabricated)

On the current dataset (3,379 records / 50 classes) this produces:

| Model | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| Multinomial Naive Bayes | 89.5 | 85.2 | 85.6 | 85.2 |
| Random Forest | 91.8 | 91.2 | 91.3 | 91.2 |
| Linear SVM | 93.7 | 93.6 | 93.6 | 93.6 |
| **TF-IDF + Class-Balanced LogReg** | **93.5** | **93.3** | **93.3** | **93.3** |

(Re-run the script yourself to reproduce/verify — numbers may shift slightly with the
random seed removed.)

## 3. Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

Interactive docs: http://localhost:8000/docs

## 4. Key endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/signup` | Create account, returns JWT |
| POST | `/auth/login` | Login, returns JWT |
| POST | `/consult` | Run full 10-stage pipeline (anonymous) |
| POST | `/consult/authenticated` | Same, tied to logged-in user + saved to history |
| GET | `/consult/history` | Logged-in user's past consultations |
| POST | `/report/pdf` | ReportLab PDF of a consultation |
| POST | `/report/voice` | gTTS voice summary (mp3) |
| GET | `/health` | Liveness + classifier-ready check |

### Example `/consult` request

```json
{
  "patient_name": "Ravi",
  "symptoms": "fever with chills and body pain for 2 days",
  "age": 28,
  "gender": "male",
  "allergies": ["penicillin"],
  "conditions": []
}
```

## 5. Pipeline stages (matches the paper 1:1)

1. **Patient Agent** — symptom/attribute extraction (`agents/patient_agent.py`)
2. **Triage Tree Agent** — plausibility + red-flag screening (`agents/patient_agent.py`)
3. **Diagnosis Supervisor** — ML classifier, confidence-gated LLaMA (Groq) fallback
   at τ=0.35 (`agents/diagnosis_agent.py`)
4. **Safety Agent** — over-diagnosis flag for low-specificity input (`agents/diagnosis_agent.py`)
5. **Question Agent** — follow-up discriminating questions from `homecare_conditions.json`
   (`agents/question_agent.py`)
6. **Drug Agent** — candidate retrieval from `drugs.csv` (`agents/drug_agent.py`)
7. **Risk Agent** — age/allergy/comorbidity filtering (`agents/drug_agent.py`)
8. **Decision Agent** — merges `treatments.json` + eligible drug (`agents/decision_agent.py`)
9. **Severity Agent** — rule-based 0–100 score, LOW/MODERATE/HIGH bands (`agents/severity_agent.py`)
10. **Contraindication Agent** — final deterministic block/modify layer: pediatric aspirin,
    dengue+NSAID, penicillin allergy, geriatric renal-risk (`agents/contraindication_agent.py`)

The orchestrator (`agents/orchestrator.py`) wires all ten together and returns one
structured JSON response, including `execution_time_ms` for your latency table.

## 6. New in this update

- **`frontend/index.html`** — a complete, self-contained single-page app (no build step,
  no npm). Covers: Symptom Checker form → results (diagnosis, severity badge, treatment,
  safety warnings, follow-up questions, PDF download, voice playback), auth (sign
  in/up), consultation History, and an Analytics Dashboard. Just open the file in a
  browser once the backend is running (see step 8).
- **`/chatbot/ask`** — "Dr. MedAI" conversational assistant (Groq/LLaMA). It is
  explicitly instructed never to diagnose or prescribe — for symptom talk it points the
  user back to the Symptom Checker, so it can never bypass the 10-stage safety pipeline.
- **`/analytics/summary`, `/analytics/audit-log`** — dashboard data: total consultations,
  top predicted conditions, safety-action breakdown (APPROVED/BLOCKED/MODIFIED), chatbot
  usage, and a full audit trail (every CONSULT, SAFETY_BLOCK, and CHATBOT_QUERY event).
- **Multilingual output** — pass `"lang": "ta"` or `"lang": "hi"` in a `/consult`
  request; the *clinical* JSON (drug names, dosages, safety rules) always stays in
  English/canonical form — only the patient-facing summary sentence is translated via
  the LLM. This keeps the deterministic safety logic language-independent.
- **Audit logging** (`AuditLog`, `ChatMessage` tables) — every consultation, safety
  block, and chatbot exchange is now persisted for the dashboard/audit trail shown in
  your architecture diagram.

## 7. What's still not included

- A Next.js build (the frontend here is plain HTML/JS instead — it works immediately
  with zero setup, which matters more today; port it into your existing `frontend/`
  Next.js project later if you want the exact stack from the diagram)
- Docker/deployment config
- Re-verify the four exact paper scenarios against your specific `drugs.csv` rows —
  I live-tested penicillin-allergy blocking and pediatric age-restriction during this
  build and both fired correctly.

## 8. Running frontend + backend together

```bash
# Terminal 1
cd cdss-backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 — just open the file, no server needed for the frontend itself
# Windows:  double-click frontend/index.html
# Mac/Linux: open frontend/index.html
```

The frontend calls `http://localhost:8000` by default. To point it at a different
backend URL, open the browser dev console on the page and run:
```js
localStorage.setItem('API_BASE', 'https://your-deployed-backend.com')
```
then reload the page.

## 9. Important notes

- If `GROQ_API_KEY` is left blank, the LLM fallback, chatbot, and translation stages
  no-op gracefully (log the reason, degrade cleanly) — the core app still runs fully
  offline.
- Data files in `app/data/` are exact copies of what you uploaded. Re-run step 2 any
  time you update `patient_training_deep.csv`.
