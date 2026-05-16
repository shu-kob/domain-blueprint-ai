from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.schemas.chat import ChatMessage, ChatResponse, ModelName
from app.schemas.uml import DiagramRead


@dataclass
class ChatTurn:
    diagram: DiagramRead
    messages: list[ChatMessage]
    model: ModelName


class AIProvider(Protocol):
    def chat(self, turn: ChatTurn) -> ChatResponse: ...
