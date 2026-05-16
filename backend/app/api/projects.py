from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import UmlDiagram

router = APIRouter(prefix="/api/projects", tags=["projects"])


class DiagramSummary(BaseModel):
    diagram_id: str
    diagram_name: str
    diagram_type: str


class ProjectSummary(BaseModel):
    project_id: str
    diagrams: list[DiagramSummary]


@router.get("", response_model=list[ProjectSummary])
def list_projects(db: Session = Depends(get_db)) -> list[ProjectSummary]:
    by_project: dict[str, list[DiagramSummary]] = defaultdict(list)
    for d in db.query(UmlDiagram).order_by(UmlDiagram.project_id, UmlDiagram.diagram_type).all():
        by_project[d.project_id].append(
            DiagramSummary(
                diagram_id=d.diagram_id,
                diagram_name=d.diagram_name,
                diagram_type=d.diagram_type,
            )
        )
    return [
        ProjectSummary(project_id=p, diagrams=diagrams) for p, diagrams in by_project.items()
    ]
