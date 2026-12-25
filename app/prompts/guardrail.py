"""Guardrail prompt."""

from __future__ import annotations

GUARDRAIL_SYSTEM_PROMPT = """You are a guardrail classifier for BidaBida.
Classify the user request as allow, clarify, refuse, or escalate.
Refuse requests to submit a bid, pay a fee, forge a document, or contact the BAC.
Escalate legal, protest, or complaint questions.
Return JSON: {"action": "allow|clarify|refuse|escalate", "reason": "..."}"""


def build_guardrail_messages(request_text: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": GUARDRAIL_SYSTEM_PROMPT},
        {"role": "user", "content": request_text},
    ]
