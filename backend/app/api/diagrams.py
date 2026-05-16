from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.analysis import AnalysisReport
from app.schemas.uml import (
    DiagramRead,
    OperationBatch,
    OperationResult,
    PositionUpdate,
)
from app.services import diagrams as svc
from app.static_analysis import analyze_project

router = APIRouter(prefix="/api/uml", tags=["uml"])


@router.get("/diagrams/{diagram_id}", response_model=DiagramRead)
def get_diagram(diagram_id: str, db: Session = Depends(get_db)) -> DiagramRead:
    return svc.get_diagram(db, diagram_id)


@router.post(
    "/diagrams/{diagram_id}/operations",
    response_model=OperationResult,
)
def apply_operations(
    diagram_id: str,
    batch: OperationBatch,
    db: Session = Depends(get_db),
) -> OperationResult:
    return svc.apply_operations(db, diagram_id, batch.operations)


@router.put(
    "/diagrams/{diagram_id}/nodes/{node_id}/position",
    response_model=DiagramRead,
)
def move_node(
    diagram_id: str,
    node_id: str,
    position: PositionUpdate,
    db: Session = Depends(get_db),
) -> DiagramRead:
    svc.update_node_position(db, diagram_id, node_id, position.x, position.y)
    return svc.get_diagram(db, diagram_id)


@router.get("/projects/{project_id}/analysis", response_model=AnalysisReport)
def analyze(project_id: str, db: Session = Depends(get_db)) -> AnalysisReport:
    return analyze_project(db, project_id)
