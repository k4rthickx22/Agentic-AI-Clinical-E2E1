from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.db import engine
from app.database.models import Base
from app.routers import auth_router, consult_router, report_router, chatbot_router, analytics_router
from app.ml.classifier import disease_classifier

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Agentic AI Clinical Decision Support System",
    description="10-stage multi-agent clinical decision support prototype API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(consult_router.router)
app.include_router(report_router.router)
app.include_router(chatbot_router.router)
app.include_router(analytics_router.router)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "classifier_ready": disease_classifier.is_ready(),
    }


@app.get("/")
def root():
    return {
        "message": "Agentic AI Clinical Decision Support System API",
        "docs": "/docs",
    }
