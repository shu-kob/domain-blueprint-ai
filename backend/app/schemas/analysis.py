from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

Severity = Literal["error", "warning", "info"]


class AnalysisIssue(BaseModel):
    code: str
    severity: Severity
    message: str
    diagram_id: str | None = None
    node_id: str | None = None
    edge_id: str | None = None


class AnalysisReport(BaseModel):
    ok: bool
    issues: list[AnalysisIssue]
