from fastapi import APIRouter, HTTPException
from models.schemas import PlanRequest, PlanResponse
from services.planner import plan_actions
from routes.sessions import is_killed, SESSIONS
import uuid

router = APIRouter()


@router.post("/api/plan", response_model=PlanResponse)
def plan(req: PlanRequest):
    session_id = req.session_id or str(uuid.uuid4())
    if session_id not in SESSIONS:
        SESSIONS[session_id] = {"killed": False}

    if is_killed(session_id):
        raise HTTPException(
            status_code=409,
            detail="Session has been halted by the kill switch. No plan will be returned.",
        )

    # Server-side belt-and-braces check: refuse to plan if any field looks like
    # it might carry a raw value instead of a placeholder tag. This is the
    # backend actively enforcing the "never receive raw PII" guarantee rather
    # than just trusting the frontend.
    for f in req.fields:
        if f.type != "UNKNOWN" and not (f.placeholder.startswith("<") and f.placeholder.endswith(">")):
            raise HTTPException(
                status_code=400,
                detail=f"Field '{f.label}' does not look like a typed placeholder. "
                       f"Refusing to plan -- this endpoint must never receive raw PII.",
            )

    actions, processing_ms = plan_actions(req.task, req.fields)
    return PlanResponse(
        session_id=session_id,
        actions=actions,
        planner_type="local-rule-based",
        processing_ms=round(processing_ms, 3),
    )
