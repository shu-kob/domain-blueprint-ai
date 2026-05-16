from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.uml import Operation

ModelName = Literal[
    "gemini-3-flash",
    "gemini-3.1-pro",
    "claude-sonnet-4.6",
    "claude-opus-4.7",
]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    diagram_id: str
    model: ModelName = "claude-sonnet-4.6"
    messages: list[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    operations: list[Operation] = Field(default_factory=list)
    model: ModelName
