"""Model router with primary and fallback providers."""

from __future__ import annotations

from dataclasses import dataclass

from app.models.base import ModelError, ModelProvider, ModelResponse


class ModelUnavailable(RuntimeError):
    """Raised when both the primary and fallback providers fail."""


@dataclass
class ModelRouter:
    """Try the primary provider, then the fallback provider."""

    primary: ModelProvider
    fallback: ModelProvider
    max_retries: int = 1

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        json_mode: bool = False,
        max_tokens: int = 1024,
        temperature: float = 0.0,
    ) -> ModelResponse:
        last_error: Exception | None = None
        for _ in range(self.max_retries + 1):
            try:
                return await self.primary.complete(
                    messages,
                    json_mode=json_mode,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
            except Exception as exc:  # noqa: BLE001 - fallback must catch provider errors
                last_error = exc

        try:
            response = await self.fallback.complete(
                messages,
                json_mode=json_mode,
                max_tokens=max_tokens,
                temperature=temperature,
            )
        except Exception as exc:  # noqa: BLE001
            raise ModelUnavailable(
                f"primary and fallback failed: {type(last_error).__name__}: {last_error}; "
                f"{type(exc).__name__}: {exc}"
            ) from exc

        response.fallback_used = True
        response.fallback_reason = f"primary failed: {type(last_error).__name__}"
        return response
