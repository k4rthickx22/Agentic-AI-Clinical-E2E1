import os
import re
import uuid
import time
import json
from datetime import datetime
from typing import Dict, Any, Optional

from fastapi import FastAPI, Request, Response, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from database.db import engine, SessionLocal
from database.models import Base
from api.diagnosis_api import router as diagnosis_router
from api.auth_api import router as auth_router
from api.vision_api import router as vision_router

# Auto-create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Clinic DSS API",
    version="2.0.0",
    description="Production-hardened Evidence-Based Clinical Decision Support System"
)

# ── In-Memory Observability & Safety Metrics Counters ────────────────────────
METRICS: Dict[str, Any] = {
    "start_time": datetime.utcnow().isoformat(),
    "total_requests": 0,
    "diagnostic_outcomes": {
        "DIAGNOSTIC_ASSESSMENT": 0,
        "NEEDS_MORE_INFORMATION": 0,
        "RED_FLAG_ESCALATION": 0,
        "INSUFFICIENT_INFORMATION": 0,
        "CONFLICTING_EVIDENCE": 0,
        "UNSUPPORTED_DIAGNOSIS": 0,
    },
    "treatment_outcomes": {
        "TREATMENT_GUIDANCE_ALLOWED": 0,
        "TREATMENT_GUIDANCE_LIMITED": 0,
        "TREATMENT_REQUIRES_CLINICIAN": 0,
        "TREATMENT_BLOCKED": 0,
        "EMERGENCY_ESCALATION": 0,
    },
    "red_flag_escalations": 0,
    "treatment_blocks": 0,
    "errors_5xx": 0,
}

def record_metric(category: str, key: Optional[str] = None):
    """Safely increments metric counters."""
    try:
        if category == "total_requests":
            METRICS["total_requests"] += 1
        elif category == "errors_5xx":
            METRICS["errors_5xx"] += 1
        elif category == "red_flag_escalation":
            METRICS["red_flag_escalations"] += 1
        elif category == "treatment_block":
            METRICS["treatment_blocks"] += 1
        elif category == "diagnostic_outcome" and key in METRICS["diagnostic_outcomes"]:
            METRICS["diagnostic_outcomes"][key] += 1
        elif category == "treatment_outcome" and key in METRICS["treatment_outcomes"]:
            METRICS["treatment_outcomes"][key] += 1
    except Exception:
        pass


# ── Correlation ID & Request Tracing Middleware ──────────────────────────────
class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """
    Ensures every request has a validated X-Correlation-ID header.
    Propagates correlation ID through response headers and request state.
    """
    CORRELATION_HEADER = "X-Correlation-ID"
    SAFE_ID_REGEX = re.compile(r"^[a-zA-Z0-9_\-\.]{8,64}$")

    async def dispatch(self, request: Request, call_next):
        record_metric("total_requests")

        # 1. Validate or generate correlation ID
        incoming_id = request.headers.get(self.CORRELATION_HEADER) or request.headers.get("X-Request-ID")
        if incoming_id and self.SAFE_ID_REGEX.match(incoming_id):
            correlation_id = incoming_id
        else:
            correlation_id = uuid.uuid4().hex

        request.state.correlation_id = correlation_id
        start_time = time.time()

        try:
            response: Response = await call_next(request)
            process_time_ms = int((time.time() - start_time) * 1000)
            response.headers[self.CORRELATION_HEADER] = correlation_id
            response.headers["X-Response-Time-Ms"] = str(process_time_ms)
            return response
        except Exception as exc:
            record_metric("errors_5xx")
            process_time_ms = int((time.time() - start_time) * 1000)
            print(f"[ERROR] CorrelationID={correlation_id} Path={request.url.path} Failed: {type(exc).__name__}")
            raise exc


app.add_middleware(CorrelationIdMiddleware)

# ── CORS Hardening ───────────────────────────────────────────────────────────
cors_origins_env = os.getenv("CORS_ORIGINS")
if cors_origins_env:
    origins = [orig.strip() for orig in cors_origins_env.split(",") if orig.strip()]
    allow_creds = True
else:
    # Default to local frontend origins in development
    origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "https://mydoctor-iti2.onrender.com"
    ]
    allow_creds = True

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=allow_creds,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Correlation-ID", "X-Response-Time-Ms", "X-TTS-Fallback"],
)

# ── Include Routers ──────────────────────────────────────────────────────────
app.include_router(diagnosis_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(vision_router)

# ── Root & Health Check Endpoints ────────────────────────────────────────────
@app.get("/")
def home():
    return {
        "message": "AI Clinic DSS Backend v2.0 Running",
        "status": "online",
        "docs_url": "/docs"
    }


@app.get("/health")
@app.get("/api/health")
def liveness(request: Request):
    """
    Liveness probe: answers 'Is the application process alive and responding?'
    Returns 200 immediately without heavy dependency calls.
    """
    correlation_id = getattr(request.state, "correlation_id", "N/A")
    return {
        "status": "ok",
        "service": "AI Clinic DSS",
        "version": "2.0.0",
        "correlation_id": correlation_id,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health/ready")
@app.get("/api/health/ready")
def readiness(request: Request):
    """
    Readiness probe: answers 'Can the clinical system safely accept clinical requests?'
    Strictly verifies genuinely required dependencies:
    - Database connectivity
    - treatments.json clinical reference
    - drugs.csv clinical reference
    - ML model or dataset availability
    - Diagnostic & Treatment Safety Gates
    """
    correlation_id = getattr(request.state, "correlation_id", "N/A")
    checks: Dict[str, Any] = {}
    is_ready = True
    base_dir = os.path.dirname(__file__)

    # 1. Database Check
    try:
        from sqlalchemy import text
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        checks["database"] = {"status": "connected"}
    except Exception as e:
        checks["database"] = {"status": "error", "detail": "Database connection failed"}
        is_ready = False

    # 2. treatments.json Check
    treatments_path = os.path.join(base_dir, "data", "treatments.json")
    if os.path.exists(treatments_path) and os.path.getsize(treatments_path) > 1000:
        try:
            with open(treatments_path, "r", encoding="utf-8") as f:
                t_data = json.load(f)
                checks["treatments_kb"] = {"status": "loaded", "entries": len(t_data)}
        except Exception:
            checks["treatments_kb"] = {"status": "corrupt", "detail": "treatments.json unparseable"}
            is_ready = False
    else:
        checks["treatments_kb"] = {"status": "missing", "detail": "treatments.json not found"}
        is_ready = False

    # 3. drugs.csv Check
    drugs_path = os.path.join(base_dir, "data", "drugs.csv")
    if os.path.exists(drugs_path) and os.path.getsize(drugs_path) > 1000:
        checks["drugs_kb"] = {"status": "available"}
    else:
        checks["drugs_kb"] = {"status": "missing"}
        is_ready = False

    # 4. ML Model / Training Dataset Check
    model_path = os.path.join(base_dir, "models", "disease_model.pkl")
    dataset_path = os.path.join(base_dir, "data", "patient_training_deep.csv")
    if os.path.exists(model_path) or os.path.exists(dataset_path):
        checks["diagnostic_model"] = {"status": "ready"}
    else:
        checks["diagnostic_model"] = {"status": "unavailable", "detail": "No model or training data"}
        is_ready = False

    # 5. Safety Gates Initialization
    try:
        from agents.diagnostic_safety_gate import DiagnosticSafetyGate
        from agents.treatment_safety_gate import TreatmentSafetyGate
        _ = DiagnosticSafetyGate()
        _ = TreatmentSafetyGate()
        checks["safety_gates"] = {"status": "initialized", "mode": "deterministic"}
    except Exception as e:
        checks["safety_gates"] = {"status": "error", "detail": str(e)}
        is_ready = False

    status_code = status.HTTP_200_OK if is_ready else status.HTTP_503_SERVICE_UNAVAILABLE
    response_payload = {
        "status": "ready" if is_ready else "not_ready",
        "clinical_readiness": is_ready,
        "correlation_id": correlation_id,
        "dependencies": checks,
        "timestamp": datetime.utcnow().isoformat()
    }

    if not is_ready:
        raise HTTPException(status_code=status_code, detail=response_payload)

    return response_payload


@app.get("/api/metrics")
def get_metrics():
    """Returns runtime observability and safety decision metrics."""
    return METRICS