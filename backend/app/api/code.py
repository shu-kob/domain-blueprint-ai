from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.codegen import generate_project_zip
from app.codegen.generator import CodegenError
from app.db.session import get_db
from app.static_analysis import analyze_project

router = APIRouter(prefix="/api/code", tags=["code"])


@router.post("/generate")
def generate(
    project_id: str,
    force: bool = False,
    db: Session = Depends(get_db),
) -> Response:
    """Validate the design, then stream the generated ZIP."""
    report = analyze_project(db, project_id)
    if not report.ok and not force:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "static analysis failed; pass force=true to bypass",
                "issues": [issue.model_dump() for issue in report.issues],
            },
        )
    try:
        payload = generate_project_zip(db, project_id)
    except CodegenError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(
        content=payload,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={project_id}.zip"},
    )
