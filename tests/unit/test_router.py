"""Model router fallback tests."""

from __future__ import annotations

import asyncio

from app.agent.router import ModelRouter
from app.models.base import ModelError, ModelProvider, ModelResponse


class FakeProvider(ModelProvider):
    def __init__(self, name: str, fail: bool = False) -> None:
        self.name = name
        self.model = f"{name}-model"
        self.fail = fail

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        json_mode: bool = False,
        max_tokens: int = 1024,
        temperature: float = 0.0,
    ) -> ModelResponse:
        if self.fail:
            raise ModelError("boom")
        return ModelResponse(text="ok", provider=self.name, model=self.model)


def test_router_falls_back() -> None:
    router = ModelRouter(
        primary=FakeProvider("primary", fail=True),
        fallback=FakeProvider("fallback"),
    )
    response = asyncio.run(router.complete([{"role": "user", "content": "hi"}]))
    assert response.provider == "fallback"
    assert response.fallback_used is True
    assert response.fallback_reason is not None
