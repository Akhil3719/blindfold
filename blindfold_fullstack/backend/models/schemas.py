"""
Pydantic schemas for the Blindfold backend.

IMPORTANT PRIVACY NOTE:
SanitizedField only ever carries a placeholder tag (e.g. "<PII:AADHAAR:1>") as its
`value`. The backend is architecturally never sent raw PII — the frontend is
responsible for detection + redaction locally, before anything is transmitted.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class SanitizedField(BaseModel):
    label: str
    type: str                 # NAME | AADHAAR | PAN | PHONE | EMAIL | ADDRESS | PASSWORD | FACE | UNKNOWN
    placeholder: str          # e.g. "<PII:AADHAAR:1>" -- never a real value
    uncertain: bool = False


class PlanRequest(BaseModel):
    task: str = Field(..., description="Natural-language description of what the agent should do")
    fields: List[SanitizedField]
    session_id: Optional[str] = None


class PlannedAction(BaseModel):
    action: str                # "fill" | "click" | "scroll"
    target: str                # field label or element name
    value: Optional[str] = None  # placeholder only, never a real value
    confidence: float


class PlanResponse(BaseModel):
    session_id: str
    actions: List[PlannedAction]
    planner_type: str          # "local-rule-based" (honest label, no real LLM claimed)
    processing_ms: float


class SessionStartResponse(BaseModel):
    session_id: str


class KillResponse(BaseModel):
    session_id: str
    status: str
    message: str
