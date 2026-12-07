# Agentic AI Clinical Decision Support System — Agentic AI Clinical Decision Support System

Full-stack implementation matching the 10-agent architecture diagram: FastAPI backend
(10-stage pipeline, ML classifier, LLaMA/Groq fallback, drug safety, PDF/voice reports,
Dr. MedAI chatbot, analytics) + Next.js 16 frontend (symptom checker, history,
dashboard, multilingual EN/TA/HI).

## Quick start

```bash
# 1. Backend
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add your GROQ_API_KEY for LLM fallback/chatbot/translation
python -m app.ml.train_classifier
uvicorn app.main:app --reload --port 8000

# 2. Frontend (separate terminal)
cd frontend
npm install
cp .env.local.example .env.local
npm run dev                   # http://localhost:3000
```

See `backend/README.md` and `frontend/README.md` for full details, endpoint list, and
what was verified before handoff.

## Status

Everything in here was actually run and tested during the build — not just written:
- Classifier trained on your real `patient_training_deep.csv` (93.3% CV accuracy)
- All API endpoints hit live via FastAPI TestClient (auth, consult, history, analytics,
  chatbot, PDF/voice)
- Frontend: `tsc --noEmit`, `npm run build`, `npm run lint`, `npm run start` all clean
- Every API response shape checked field-by-field against the frontend TypeScript types

Not yet done: merged into your actual `Agentic-AI-Clinical-E2E1` repo (this is a fresh
build since I only had a folder screenshot of your real repo, not its file contents),
Docker/deployment, a real-browser click-through (no browser binary in this environment).
