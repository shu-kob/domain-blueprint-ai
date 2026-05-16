from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, code, diagrams, projects, search
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="ADDE — AI-Driven Design Explorer",
    version="0.1.0",
    description=(
        "Spec-DD/DDD/TDD platform: UML topology in PostgreSQL, AI prompt → UML "
        "operation parser, static-analysis architecture gate, DDD/TDD code generator."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(diagrams.router)
app.include_router(chat.router)
app.include_router(code.router)
app.include_router(search.router)
app.include_router(projects.router)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok", "ai_provider": settings.ai_provider}
