"""Planner state tests."""

from __future__ import annotations

from app.agent.planner import PlanState


def test_plan_states() -> None:
    assert PlanState.EXTRACT.value == "extract"
    assert PlanState.REFUSE.value == "refuse"
    assert PlanState.ESCALATE.value == "escalate"
