"""HTTP API shared by the Discord bot, glasses and web clients."""
from __future__ import annotations

import os
import secrets
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from shadowcraftai.knowledge import answer_question
from shadowcraftai.storage import add_message, add_knowledge, get_history, init_db

app = FastAPI(title="ShadowcraftAI API", version="0.8.0",
              description="One shared answer engine for web, Discord and AR glasses.")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=1, max_length=120)


class KnowledgeRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    answer: str = Field(min_length=2, max_length=8000)


def check_key(authorization: Optional[str]):
    expected = os.getenv("SHADOWCRAFTAI_API_KEY", "").strip()
    if not expected:
        raise HTTPException(status_code=503, detail="API nie jest skonfigurowane: ustaw SHADOWCRAFTAI_API_KEY.")
    supplied = (authorization or "").removeprefix("Bearer ").strip()
    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Nieprawidłowy klucz API.")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"ok": True, "name": "ShadowcraftAI", "version": "0.8.0"}


@app.post("/chat")
def chat(payload: ChatRequest, authorization: Optional[str] = Header(default=None)):
    check_key(authorization)
    history = get_history(payload.session_id, limit=8)
    question = payload.message.strip()
    # Resolve short follow-ups using the last user topic, without pretending to
    # perform unrestricted reasoning.
    if len(question.split()) <= 5 and history:
        previous_user = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
        if previous_user and question.lower() not in {"hej", "cześć", "dzięki", "tak", "nie"}:
            question_for_search = previous_user + " " + question
        else:
            question_for_search = question
    else:
        question_for_search = question

    answer, confidence, source = answer_question(question_for_search)
    add_message(payload.session_id, "user", payload.message)
    add_message(payload.session_id, "assistant", answer)
    return {
        "answer": answer,
        "engine": "retrieval-qa",
        "confidence": round(float(confidence), 3),
        "matched_question": source,
        "session_id": payload.session_id,
    }


@app.get("/history/{session_id}")
def history(session_id: str, authorization: Optional[str] = Header(default=None)):
    check_key(authorization)
    return {"session_id": session_id, "messages": get_history(session_id, limit=30)}


@app.delete("/history/{session_id}")
def delete_history(session_id: str, authorization: Optional[str] = Header(default=None)):
    check_key(authorization)
    from shadowcraftai.storage import clear_history
    clear_history(session_id)
    return {"ok": True, "session_id": session_id}


@app.post("/knowledge")
def learn(payload: KnowledgeRequest, authorization: Optional[str] = Header(default=None)):
    check_key(authorization)
    add_knowledge(payload.question, payload.answer)
    return {"ok": True, "message": "Dodano przykład do bazy wiedzy."}
