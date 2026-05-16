from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import UmlDiagram, UmlEdge, UmlNode
from app.schemas.uml import (
    DiagramRead,
    EdgeRead,
    NodeRead,
    Operation,
    OperationResult,
)


def get_diagram(db: Session, diagram_id: str) -> DiagramRead:
    diagram = db.get(UmlDiagram, diagram_id)
    if diagram is None:
        raise HTTPException(status_code=404, detail=f"diagram '{diagram_id}' not found")
    return DiagramRead(
        diagram_id=diagram.diagram_id,
        project_id=diagram.project_id,
        diagram_name=diagram.diagram_name,
        diagram_type=diagram.diagram_type,  # type: ignore[arg-type]
        nodes=[
            NodeRead(
                node_id=n.node_id,
                node_type=n.node_type,
                node_name=n.node_name,
                properties=n.properties or {},
                x=n.x,
                y=n.y,
            )
            for n in diagram.nodes
        ],
        edges=[
            EdgeRead(
                edge_id=e.edge_id,
                source_node_id=e.source_node_id,
                target_node_id=e.target_node_id,
                relation_type=e.relation_type,
                label=e.label,
            )
            for e in diagram.edges
        ],
    )


def apply_operations(
    db: Session, diagram_id: str, operations: list[Operation]
) -> OperationResult:
    diagram = db.get(UmlDiagram, diagram_id)
    if diagram is None:
        raise HTTPException(status_code=404, detail=f"diagram '{diagram_id}' not found")

    applied = 0
    for operation in operations:
        applied += _apply_one(db, diagram_id, operation)

    db.commit()
    return OperationResult(applied=applied, diagram=get_diagram(db, diagram_id))


def _apply_one(db: Session, diagram_id: str, operation: Operation) -> int:
    if operation.op == "add_node":
        if operation.node is None:
            raise HTTPException(status_code=400, detail="add_node requires `node`")
        n = operation.node
        db.merge(
            UmlNode(
                diagram_id=diagram_id,
                node_id=n.node_id,
                node_type=n.node_type,
                node_name=n.node_name,
                properties=n.properties,
                x=n.x,
                y=n.y,
            )
        )
        return 1

    if operation.op == "update_node":
        if operation.node is None:
            raise HTTPException(status_code=400, detail="update_node requires `node`")
        n = operation.node
        existing = db.get(UmlNode, (diagram_id, n.node_id))
        if existing is None:
            raise HTTPException(status_code=404, detail=f"node '{n.node_id}' not found")
        existing.node_type = n.node_type
        existing.node_name = n.node_name
        existing.properties = n.properties
        existing.x = n.x
        existing.y = n.y
        return 1

    if operation.op == "delete_node":
        node_id = operation.node_id or (operation.node.node_id if operation.node else None)
        if not node_id:
            raise HTTPException(status_code=400, detail="delete_node requires `node_id`")
        existing = db.get(UmlNode, (diagram_id, node_id))
        if existing is not None:
            db.delete(existing)
        # Cascade incident edges
        for edge in list(
            db.query(UmlEdge).filter(
                UmlEdge.diagram_id == diagram_id,
                (UmlEdge.source_node_id == node_id) | (UmlEdge.target_node_id == node_id),
            )
        ):
            db.delete(edge)
        return 1

    if operation.op == "add_edge":
        if operation.edge is None:
            raise HTTPException(status_code=400, detail="add_edge requires `edge`")
        e = operation.edge
        db.merge(
            UmlEdge(
                diagram_id=diagram_id,
                edge_id=e.edge_id,
                source_node_id=e.source_node_id,
                target_node_id=e.target_node_id,
                relation_type=e.relation_type,
                label=e.label,
            )
        )
        return 1

    if operation.op == "update_edge":
        if operation.edge is None:
            raise HTTPException(status_code=400, detail="update_edge requires `edge`")
        e = operation.edge
        existing = db.get(UmlEdge, (diagram_id, e.edge_id))
        if existing is None:
            raise HTTPException(status_code=404, detail=f"edge '{e.edge_id}' not found")
        existing.source_node_id = e.source_node_id
        existing.target_node_id = e.target_node_id
        existing.relation_type = e.relation_type
        existing.label = e.label
        return 1

    if operation.op == "delete_edge":
        edge_id = operation.edge_id or (operation.edge.edge_id if operation.edge else None)
        if not edge_id:
            raise HTTPException(status_code=400, detail="delete_edge requires `edge_id`")
        existing = db.get(UmlEdge, (diagram_id, edge_id))
        if existing is not None:
            db.delete(existing)
        return 1

    raise HTTPException(status_code=400, detail=f"unknown op '{operation.op}'")


def update_node_position(db: Session, diagram_id: str, node_id: str, x: float, y: float) -> NodeRead:
    node = db.get(UmlNode, (diagram_id, node_id))
    if node is None:
        raise HTTPException(status_code=404, detail=f"node '{node_id}' not found")
    node.x = x
    node.y = y
    db.commit()
    db.refresh(node)
    return NodeRead(
        node_id=node.node_id,
        node_type=node.node_type,
        node_name=node.node_name,
        properties=node.properties or {},
        x=node.x,
        y=node.y,
    )
