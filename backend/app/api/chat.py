from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.ai import ChatTurn, get_ai_provider
from app.db.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services import diagrams as svc

router = APIRouter(prefix="/api/uml", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    diagram = svc.get_diagram(db, payload.diagram_id)
    if not payload.messages:
        raise HTTPException(status_code=400, detail="messages must not be empty")
    provider = get_ai_provider()
    return provider.chat(
        ChatTurn(diagram=diagram, messages=payload.messages, model=payload.model)
    )
