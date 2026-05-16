"""Architecture gate — runs the validators required by spec §4.2.

* Cycle detection over dependency / generalization graph
* DDD boundary: external references must go through Aggregate Root
* Sequence ↔ Class cross-check: messages must exist as methods on the target class
"""
from __future__ import annotations

from collections import defaultdict

from sqlalchemy.orm import Session

from app.models import UmlDiagram, UmlEdge, UmlNode
from app.schemas.analysis import AnalysisIssue, AnalysisReport

_DEP_RELATIONS = {"dependency", "generalization", "association"}


def analyze_project(db: Session, project_id: str) -> AnalysisReport:
    diagrams = (
        db.query(UmlDiagram).filter(UmlDiagram.project_id == project_id).all()
    )

    issues: list[AnalysisIssue] = []
    issues.extend(_detect_cycles(diagrams))
    issues.extend(_check_ddd_boundary(diagrams))
    issues.extend(_cross_check_sequence_and_class(diagrams))

    ok = not any(i.severity == "error" for i in issues)
    return AnalysisReport(ok=ok, issues=issues)


# ---------- 1. Cycle detection ----------


def _detect_cycles(diagrams: list[UmlDiagram]) -> list[AnalysisIssue]:
    issues: list[AnalysisIssue] = []
    for diagram in diagrams:
        if diagram.diagram_type != "class":
            continue

        graph: dict[str, list[str]] = defaultdict(list)
        edge_lookup: dict[tuple[str, str], UmlEdge] = {}
        for edge in diagram.edges:
            if edge.relation_type not in _DEP_RELATIONS:
                continue
            graph[edge.source_node_id].append(edge.target_node_id)
            edge_lookup[(edge.source_node_id, edge.target_node_id)] = edge

        cycle = _find_cycle(graph)
        if cycle:
            chain = " -> ".join(cycle)
            issues.append(
                AnalysisIssue(
                    code="CYCLE_DETECTED",
                    severity="error",
                    message=f"Cyclic dependency in class diagram: {chain}",
                    diagram_id=diagram.diagram_id,
                )
            )
    return issues


def _find_cycle(graph: dict[str, list[str]]) -> list[str] | None:
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = defaultdict(lambda: WHITE)
    parent: dict[str, str | None] = {}

    def dfs(start: str) -> list[str] | None:
        stack: list[tuple[str, int]] = [(start, 0)]
        color[start] = GRAY
        parent[start] = None
        while stack:
            node, i = stack[-1]
            neighbours = graph.get(node, [])
            if i < len(neighbours):
                stack[-1] = (node, i + 1)
                nxt = neighbours[i]
                if color[nxt] == GRAY:
                    cycle = [nxt, node]
                    while parent.get(node) is not None and parent[node] != nxt:
                        node = parent[node]  # type: ignore[assignment]
                        cycle.append(node)
                    cycle.append(nxt)
                    cycle.reverse()
                    return cycle
                if color[nxt] == WHITE:
                    color[nxt] = GRAY
                    parent[nxt] = node
                    stack.append((nxt, 0))
            else:
                color[node] = BLACK
                stack.pop()
        return None

    for n in list(graph.keys()):
        if color[n] == WHITE:
            cycle = dfs(n)
            if cycle:
                return cycle
    return None


# ---------- 2. DDD boundary ----------


def _check_ddd_boundary(diagrams: list[UmlDiagram]) -> list[AnalysisIssue]:
    issues: list[AnalysisIssue] = []
    for diagram in diagrams:
        if diagram.diagram_type != "class":
            continue
        nodes: dict[str, UmlNode] = {n.node_id: n for n in diagram.nodes}
        aggregates = {n.node_id for n in diagram.nodes if n.node_type == "aggregate_root"}

        # Build aggregate membership: aggregate_root --association--> entity
        membership: dict[str, str] = {}  # entity_id -> aggregate_root_id
        for edge in diagram.edges:
            if (
                edge.source_node_id in aggregates
                and edge.relation_type == "association"
            ):
                membership[edge.target_node_id] = edge.source_node_id

        for edge in diagram.edges:
            target = nodes.get(edge.target_node_id)
            source = nodes.get(edge.source_node_id)
            if target is None or source is None:
                continue
            if target.node_type != "entity":
                continue
            if source.node_type == "aggregate_root":
                continue
            # If target entity belongs to an aggregate, only that aggregate may reference it
            owner = membership.get(target.node_id)
            if owner and source.node_id != owner:
                issues.append(
                    AnalysisIssue(
                        code="DDD_BOUNDARY_VIOLATION",
                        severity="error",
                        message=(
                            f"Entity '{target.node_name}' is encapsulated by aggregate "
                            f"'{nodes[owner].node_name}' and cannot be referenced directly "
                            f"from '{source.node_name}'."
                        ),
                        diagram_id=diagram.diagram_id,
                        edge_id=edge.edge_id,
                    )
                )
    return issues


# ---------- 3. Sequence ↔ Class cross-check ----------


def _cross_check_sequence_and_class(diagrams: list[UmlDiagram]) -> list[AnalysisIssue]:
    issues: list[AnalysisIssue] = []
    class_diagrams = [d for d in diagrams if d.diagram_type == "class"]
    sequence_diagrams = [d for d in diagrams if d.diagram_type == "sequence"]
    if not class_diagrams or not sequence_diagrams:
        return issues

    # Build method index keyed by class name (case-insensitive)
    methods_by_class: dict[str, set[str]] = defaultdict(set)
    for diagram in class_diagrams:
        for node in diagram.nodes:
            for method in (node.properties or {}).get("methods", []) or []:
                if isinstance(method, dict):
                    name = method.get("name", "")
                else:
                    name = str(method)
                methods_by_class[node.node_name.lower()].add(name.split("(")[0].strip())

    for diagram in sequence_diagrams:
        lifelines = {n.node_id: n for n in diagram.nodes if n.node_type == "lifeline"}
        for edge in diagram.edges:
            if edge.relation_type not in {"message_sync", "message_async"}:
                continue
            target_lifeline = lifelines.get(edge.target_node_id)
            if target_lifeline is None or not edge.label:
                continue
            target_class = (target_lifeline.properties or {}).get(
                "class_name", target_lifeline.node_name
            )
            message_name = edge.label.split("(")[0].strip()
            available = methods_by_class.get(str(target_class).lower(), set())
            if message_name not in available:
                issues.append(
                    AnalysisIssue(
                        code="MESSAGE_METHOD_MISSING",
                        severity="error",
                        message=(
                            f"Message '{message_name}' on lifeline "
                            f"'{target_lifeline.node_name}' has no matching method on class "
                            f"'{target_class}'."
                        ),
                        diagram_id=diagram.diagram_id,
                        edge_id=edge.edge_id,
                    )
                )
    return issues
