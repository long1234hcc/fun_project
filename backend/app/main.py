from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlmodel import Session

from dotenv import load_dotenv

from .database import init_db, get_session, engine
from .models import State
from .security import hash_answer, verify_answer

app = FastAPI()


@app.on_event("startup")
def on_startup() -> None:
    # Load .env for local dev; in Docker Compose env_file provides env vars
    load_dotenv()
    init_db()

    secret = os.getenv("SECRET_ANSWER")
    with Session(engine) as session:
        state = session.get(State, 1)
        if state is None:
            if not secret:
                # Fail fast if SECRET_ANSWER missing for first-time seed
                raise RuntimeError(
                    "SECRET_ANSWER environment variable is required for initial seeding"
                )
            hashed = hash_answer(secret)
            state = State(
                id=1,
                access_answer_hash=hashed,
                status="pending",
                response=None,
                last_viewed_at=None,
            )
            session.add(state)
            session.commit()


class CheckAnswerRequest(BaseModel):
    answer: str


class CheckAnswerResponse(BaseModel):
    correct: bool


class RespondRequest(BaseModel):
    choice: str  # 'yes' or 'no'


@app.post("/api/check-answer", response_model=CheckAnswerResponse)
def check_answer(payload: CheckAnswerRequest, session: Session = Depends(get_session)) -> CheckAnswerResponse:
    state = session.get(State, 1)
    if state is None:
        raise HTTPException(status_code=500, detail="State not initialized")

    ok = verify_answer(payload.answer, state.access_answer_hash)
    return CheckAnswerResponse(correct=ok)


@app.post("/api/set-viewed")
def set_viewed(session: Session = Depends(get_session)) -> dict:
    state = session.get(State, 1)
    if state is None:
        raise HTTPException(status_code=500, detail="State not initialized")

    if state.status == "pending":
        state.status = "viewed"
        state.last_viewed_at = datetime.now(timezone.utc)
        session.add(state)
        session.commit()

    return {"status": "updated"}


@app.post("/api/respond")
def respond(payload: RespondRequest, session: Session = Depends(get_session)) -> dict:
    choice = (payload.choice or "").strip().lower()
    if choice not in {"yes", "no"}:
        raise HTTPException(status_code=400, detail="choice must be 'yes' or 'no'")

    state = session.get(State, 1)
    if state is None:
        raise HTTPException(status_code=500, detail="State not initialized")

    state.status = "answered"
    state.response = choice
    session.add(state)
    session.commit()

    return {"status": "recorded"}


@app.get("/api/admin/status")
def admin_status(session: Session = Depends(get_session)) -> dict:
    state = session.get(State, 1)
    if state is None:
        raise HTTPException(status_code=404, detail="State not initialized")

    return {
        "id": state.id,
        "status": state.status,
        "response": state.response,
        "last_viewed_at": state.last_viewed_at.isoformat() if state.last_viewed_at else None,
    }


# Serve frontend assets (index.html, app.js, style.css)
# Resolve absolute path to frontend directory that works both locally and inside Docker
docker_candidate = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
local_candidate = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))

STATIC_DIR = docker_candidate if os.path.isdir(docker_candidate) else local_candidate
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")