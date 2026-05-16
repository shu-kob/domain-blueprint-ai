from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

DiagramType = Literal["usecase", "class", "sequence"]

NodeType = Literal[
    "actor",
    "usecase",
    "entity",
    "value_object",
    "aggregate_root",
    "domain_service",
    "lifeline",
]

RelationType = Literal[
    "association",
    "generalization",
    "dependency",
    "include",
    "extend",
    "message_sync",
    "message_async",
]


class NodeRead(BaseModel):
    node_id: str
    node_type: str
    node_name: str
    properties: dict[str, Any] = Field(default_factory=dict)
    x: float = 0.0
    y: float = 0.0


class EdgeRead(BaseModel):
    edge_id: str
    source_node_id: str
    target_node_id: str
    relation_type: str
    label: str | None = None


class DiagramRead(BaseModel):
    diagram_id: str
    project_id: str
    diagram_name: str
    diagram_type: DiagramType
    nodes: list[NodeRead]
    edges: list[EdgeRead]


class NodePayload(BaseModel):
    node_id: str
    node_type: NodeType
    node_name: str
    properties: dict[str, Any] = Field(default_factory=dict)
    x: float = 0.0
    y: float = 0.0


class EdgePayload(BaseModel):
    edge_id: str
    source_node_id: str
    target_node_id: str
    relation_type: RelationType
    label: str | None = None


class PositionUpdate(BaseModel):
    x: float
    y: float


class Operation(BaseModel):
    """決定論的なUML操作コマンド (AIプロンプトから生成される)。"""

    op: Literal[
        "add_node",
        "update_node",
        "delete_node",
        "add_edge",
        "update_edge",
        "delete_edge",
    ]
    node: NodePayload | None = None
    edge: EdgePayload | None = None
    node_id: str | None = None
    edge_id: str | None = None


class OperationBatch(BaseModel):
    operations: list[Operation]


class OperationResult(BaseModel):
    applied: int
    diagram: DiagramRead
