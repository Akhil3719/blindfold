"""
services/planner.py

HONEST LABEL: this is a LOCAL RULE-BASED PLANNER, not a real LLM/VLM call.
It is deliberately built behind the exact same request/response contract a real
hosted LLM planner would use (see models/schemas.py), so a real model can be
swapped in later (see the LLM_API_KEY hook in main.py) without changing the
frontend or the API surface at all.

The planner NEVER receives raw PII -- only typed placeholders and field labels.
This function's job is only to decide *which UI action* to take for each field,
not to know or infer any real value.
"""
import time
from models.schemas import SanitizedField, PlannedAction

# Confidence the rule-based planner assigns per known field type.
# Lower confidence for uncertain/free-text fields, matching the frontend's own
# confidence-fallback UX for fields like "ADDRESS?".
TYPE_CONFIDENCE = {
    "NAME": 0.97,
    "AADHAAR": 0.98,
    "PAN": 0.97,
    "PHONE": 0.96,
    "EMAIL": 0.95,
    "PASSWORD": 0.93,
    "FACE": 0.90,
    "ADDRESS": 0.71,
    "UNKNOWN": 0.4,
}


def plan_actions(task: str, fields: list[SanitizedField]) -> tuple[list[PlannedAction], float]:
    """
    Real, deterministic function: for every sanitized field, decide a 'fill'
    action using its placeholder (never the real value, which this process
    never had access to). Ends with a 'click' on Submit.

    Returns (actions, processing_ms).
    """
    start = time.perf_counter()

    actions: list[PlannedAction] = []
    for f in fields:
        conf = TYPE_CONFIDENCE.get(f.type, 0.5)
        if f.uncertain:
            conf = min(conf, 0.72)
        actions.append(
            PlannedAction(
                action="fill",
                target=f.label,
                value=f.placeholder,
                confidence=round(conf, 3),
            )
        )

    # Every task ends with submitting the form, once all fields are filled.
    actions.append(PlannedAction(action="click", target="Submit Application", value=None, confidence=0.99))

    processing_ms = (time.perf_counter() - start) * 1000
    return actions, processing_ms
