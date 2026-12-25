"""LongCat provider."""

from __future__ import annotations

from app.config import Settings
from app.models.base import OpenAICompatibleProvider


class LongCatProvider(OpenAICompatibleProvider):
    def __init__(self, settings: Settings) -> None:
        if settings.longcat_api_key is None:
            raise ValueError("LONGCAT_API_KEY is not set")
        super().__init__(
            name="longcat",
            api_key=settings.longcat_api_key.get_secret_value(),
            base_url=settings.longcat_base_url,
            model=settings.longcat_model,
        )
