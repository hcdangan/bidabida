"""DeepSeek provider."""

from __future__ import annotations

from app.config import Settings
from app.models.base import OpenAICompatibleProvider


class DeepSeekProvider(OpenAICompatibleProvider):
    def __init__(self, settings: Settings) -> None:
        if settings.deepseek_api_key is None:
            raise ValueError("DEEPSEEK_API_KEY is not set")
        super().__init__(
            name="deepseek",
            api_key=settings.deepseek_api_key.get_secret_value(),
            base_url=settings.deepseek_base_url,
            model=settings.deepseek_model,
        )
