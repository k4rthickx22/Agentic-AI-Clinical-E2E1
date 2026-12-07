"""
Dr. MedAI Chatbot -- a conversational layer for general health questions
and follow-up chat about a consultation. It is explicitly NOT allowed to
issue a diagnosis, prescribe a drug, or override the deterministic
safety layer; for anything symptom-based it redirects to /consult so the
request goes through the real 10-stage pipeline.
"""
import os
import uuid
from typing import Optional

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from groq import Groq
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_db
from app.audit import log_action
from app.database.models import ChatMessage

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_CHAT_MODEL", "openai/gpt-oss-20b")
_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

router = APIRouter(prefix="/chatbot", tags=["chatbot"])

SYSTEM_PROMPT = (
    "You are Dr. MedAI, a friendly general-health information assistant embedded in a "
    "clinical decision-support app. Rules you must always follow:\n"
    "1. You do NOT diagnose. If the user describes symptoms they are currently experiencing, "
    "tell them briefly and warmly that you'll route that to the clinical assessment pipeline, "
    "and say they should use the Symptom Checker (the /consult flow) for an actual assessment.\n"
    "2. You do NOT prescribe or recommend specific drug names or dosages. Redirect medication "
    "questions to the clinical pipeline or a pharmacist/doctor.\n"
    "3. You CAN explain general health concepts, what a condition typically is, lifestyle "
    "advice in general terms, how the app works, and how to read a report.\n"
    "4. If the user describes anything that sounds like an emergency (severe chest pain, "
    "difficulty breathing, sudden weakness, heavy bleeding, loss of consciousness), tell them "
    "clearly and immediately to seek emergency care.\n"
    "Keep answers short (2-5 sentences) and conversational."
)


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    redirect_to_consult: bool = False


@router.post("/ask", response_model=ChatResponse)
def ask_chatbot(payload: ChatRequest, db: Session = Depends(get_db)):
    session_id = payload.session_id or str(uuid.uuid4())

    if _client is None:
        raise HTTPException(status_code=503, detail="Chatbot unavailable: GROQ_API_KEY not configured.")

    # Pull recent history for this session for context
    history = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(20)
        .all()
    )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in history:
        messages.append({"role": h.role, "content": h.content})
    messages.append({"role": "user", "content": payload.message})

    try:
        completion = _client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.4,
            max_tokens=300,
        )
        reply = completion.choices[0].message.content.strip()
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Chatbot request failed: {e}")

    db.add(ChatMessage(session_id=session_id, role="user", content=payload.message))
    db.add(ChatMessage(session_id=session_id, role="assistant", content=reply))
    db.commit()

    log_action(db, "CHATBOT_QUERY", {"session_id": session_id, "message": payload.message})

    redirect = any(
        kw in payload.message.lower()
        for kw in ["i have", "i'm feeling", "my symptom", "i am experiencing", "pain", "fever", "hurts"]
    )

    return ChatResponse(session_id=session_id, reply=reply, redirect_to_consult=redirect)


@router.get("/history/{session_id}")
def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return [{"role": r.role, "content": r.content, "created_at": r.created_at} for r in rows]
