"""Synthesis prompt."""

from __future__ import annotations

from typing import Any

SYNTHESIS_SYSTEM_PROMPT = """You are BidaBida, a bid-readiness assistant.
Write an English report from the structured tool results and retrieved passages.
Use only the citations returned by the retriever. Do not invent a citation.
If the corpus has no passage, say the rule is not in the corpus.
End with the disclaimer: "BidaBida is a decision-support tool. It is not legal advice and does not guarantee eligibility or compliance. Verify the requirements with the BAC and PhilGEPS before you bid."
"""


def build_synthesis_messages(
    results: dict[str, Any], passages: list[dict[str, Any]]
) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYNTHESIS_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Tool results:\n{results}\n\nRetrieved passages:\n{passages}",
        },
    ]
