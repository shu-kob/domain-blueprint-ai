"""Spec §3 references a BigQuery-backed design search.

In MVP we expose the endpoint with an in-memory fallback so the frontend can
develop against it. A real BigQuery implementation can replace this provider
without touching the route or contract.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import UmlDiagram, UmlNode

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchHit(BaseModel):
    diagram_id: str
    diagram_name: str
    diagram_type: str
    node_id: str
    node_name: str
    node_type: str
    snippet: str


class SearchResponse(BaseModel):
    query: str
    hits: list[SearchHit]


@router.get("", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1),
    project_id: str | None = None,
    db: Session = Depends(get_db),
) -> SearchResponse:
    query = (
        db.query(UmlNode, UmlDiagram)
        .join(UmlDiagram, UmlDiagram.diagram_id == UmlNode.diagram_id)
        .filter(UmlNode.node_name.ilike(f"%{q}%"))
    )
    if project_id:
        query = query.filter(UmlDiagram.project_id == project_id)
    hits = [
        SearchHit(
            diagram_id=d.diagram_id,
            diagram_name=d.diagram_name,
            diagram_type=d.diagram_type,
            node_id=n.node_id,
            node_name=n.node_name,
            node_type=n.node_type,
            snippet=f"{n.node_type} :: {n.node_name}",
        )
        for n, d in query.limit(50).all()
    ]
    return SearchResponse(query=q, hits=hits)
