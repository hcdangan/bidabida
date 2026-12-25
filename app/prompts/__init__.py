"""Prompt templates and variants."""

from app.prompts.extraction import EXTRACTION_SYSTEM_PROMPT, build_extraction_messages
from app.prompts.guardrail import GUARDRAIL_SYSTEM_PROMPT, build_guardrail_messages
from app.prompts.synthesis import SYNTHESIS_SYSTEM_PROMPT, build_synthesis_messages

__all__ = [
    "EXTRACTION_SYSTEM_PROMPT",
    "SYNTHESIS_SYSTEM_PROMPT",
    "GUARDRAIL_SYSTEM_PROMPT",
    "build_extraction_messages",
    "build_synthesis_messages",
    "build_guardrail_messages",
]
