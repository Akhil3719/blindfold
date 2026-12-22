"""
routes/sessions.py

Session state lives IN MEMORY ONLY (a plain dict), per the project's own
instruction: no raw PII is ever stored, and nothing here needs to persist
across a server restart. A real deployment could swap this dict for Redis
without changing the API.
"""
import uuid
from fastapi import APIRouter, HTTPException
from models.schemas import SessionStartResponse, KillResponse

router = APIRouter()

# session_id -> {"killed": bool}
SESSIONS: dict[str, dict] = {}


@router.post("/api/session/start", response_model=SessionStartResponse)
def start_session():
    session_id = str(uuid.uuid4())
    SESSIONS[session_id] = {"killed": False}
    return SessionStartResponse(session_id=session_id)


@router.post("/api/session/{session_id}/kill", response_model=KillResponse)
def kill_session(session_id: str):
    if session_id not in SESSIONS:
        raise HTTPException(status_code=404, detail="Unknown session")
    SESSIONS[session_id]["killed"] = True
    return KillResponse(
        session_id=session_id,
        status="halted",
        message="Session marked halted. Any further /api/plan calls for this "
                "session will be rejected. Note: a request already in flight "
                "to this server cannot be un-sent once it has left the client "
                "-- the kill switch prevents further action, it does not "
                "retroactively erase a request already received.",
    )


def is_killed(session_id: str | None) -> bool:
    if not session_id or session_id not in SESSIONS:
        return False
    return SESSIONS[session_id]["killed"]
