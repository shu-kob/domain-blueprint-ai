from __future__ import annotations

from app.ai.base import AIProvider
from app.ai.mock_provider import MockProvider
from app.core.config import get_settings


def get_ai_provider() -> AIProvider:
    provider = get_settings().ai_provider.lower()
    if provider == "mock":
        return MockProvider()
    if provider == "vertex":
        # MVP では未実装。将来 Vertex AI / Claude 実接続を差し込む。
        raise NotImplementedError(
            "Vertex AI provider is not wired up in MVP. Set AI_PROVIDER=mock."
        )
    raise ValueError(f"unknown AI_PROVIDER={provider}")
