"""Planner state machine (scaffold)."""

from __future__ import annotations

from enum import Enum


class PlanState(str, Enum):
    INTAKE = "intake"
    EXTRACT = "extract"
    CONFIRM = "confirm"
    PLAN = "plan"
    RUN = "run"
    SYNTHESIZE = "synthesize"
    VALIDATE = "validate"
    RESPOND = "respond"
    CLARIFY = "clarify"
    REFUSE = "refuse"
    ESCALATE = "escalate"


class Planner:
    """Deterministic state machine for the bid-readiness workflow."""

    def next_state(self, state: PlanState, context: dict) -> PlanState:
        raise NotImplementedError("Planner is not implemented in the scaffold.")
