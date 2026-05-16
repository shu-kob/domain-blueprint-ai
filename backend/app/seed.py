"""Populate sample diagrams for the local environment.

Usage:
    python -m app.seed
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.db.session import SessionLocal, engine
from app.models import UmlDiagram, UmlEdge, UmlNode

PROJECT_ID = "demo-shop"

USECASE_NODES = [
    {"node_id": "uc_actor_customer", "node_type": "actor", "node_name": "顧客", "x": 80, "y": 200},
    {"node_id": "uc_actor_admin", "node_type": "actor", "node_name": "管理者", "x": 80, "y": 420},
    {"node_id": "uc_browse", "node_type": "usecase", "node_name": "商品を閲覧する", "x": 360, "y": 100},
    {"node_id": "uc_order", "node_type": "usecase", "node_name": "注文する", "x": 360, "y": 240},
    {"node_id": "uc_ship", "node_type": "usecase", "node_name": "出荷する", "x": 360, "y": 420},
]

USECASE_EDGES = [
    {"edge_id": "ue1", "source": "uc_actor_customer", "target": "uc_browse", "rel": "association"},
    {"edge_id": "ue2", "source": "uc_actor_customer", "target": "uc_order", "rel": "association"},
    {"edge_id": "ue3", "source": "uc_actor_admin", "target": "uc_ship", "rel": "association"},
]

CLASS_NODES = [
    {
        "node_id": "cls_order",
        "node_type": "aggregate_root",
        "node_name": "Order",
        "x": 360,
        "y": 120,
        "properties": {
            "attributes": [
                {"name": "order_id", "type": "str"},
                {"name": "customer_id", "type": "str"},
                {"name": "total", "type": "Money"},
            ],
            "methods": [
                {"name": "place"},
                {"name": "cancel"},
                {"name": "ship"},
            ],
        },
    },
    {
        "node_id": "cls_order_line",
        "node_type": "entity",
        "node_name": "OrderLine",
        "x": 640,
        "y": 120,
        "properties": {
            "attributes": [
                {"name": "sku", "type": "str"},
                {"name": "quantity", "type": "int"},
            ],
            "methods": [{"name": "subtotal"}],
        },
    },
    {
        "node_id": "cls_money",
        "node_type": "value_object",
        "node_name": "Money",
        "x": 360,
        "y": 380,
        "properties": {
            "attributes": [{"name": "amount", "type": "int"}],
            "validation": [{"kind": "min", "value": 0}, {"kind": "max", "value": 100000000}],
        },
    },
    {
        "node_id": "cls_email",
        "node_type": "value_object",
        "node_name": "Email",
        "x": 80,
        "y": 380,
        "properties": {
            "attributes": [{"name": "value", "type": "str"}],
            "validation": [
                {"kind": "min_length", "value": 5},
                {"kind": "regex", "value": "[^@]+@[^@]+\\.[^@]+"},
            ],
        },
    },
    {
        "node_id": "cls_customer",
        "node_type": "aggregate_root",
        "node_name": "Customer",
        "x": 80,
        "y": 120,
        "properties": {
            "attributes": [
                {"name": "customer_id", "type": "str"},
                {"name": "email", "type": "Email"},
            ],
            "methods": [{"name": "rename"}],
        },
    },
    {
        "node_id": "cls_order_service",
        "node_type": "domain_service",
        "node_name": "OrderService",
        "x": 640,
        "y": 380,
        "properties": {
            "methods": [{"name": "place_order"}, {"name": "ship_order"}],
        },
    },
]

CLASS_EDGES = [
    {"edge_id": "ce1", "source": "cls_order", "target": "cls_order_line", "rel": "association", "label": "lines"},
    {"edge_id": "ce2", "source": "cls_order", "target": "cls_money", "rel": "dependency"},
    {"edge_id": "ce3", "source": "cls_customer", "target": "cls_email", "rel": "association"},
    {"edge_id": "ce4", "source": "cls_order_service", "target": "cls_order", "rel": "dependency"},
]

SEQUENCE_NODES = [
    {
        "node_id": "ll_customer",
        "node_type": "lifeline",
        "node_name": ":Customer",
        "x": 80,
        "y": 80,
        "properties": {"class_name": "Customer"},
    },
    {
        "node_id": "ll_order_service",
        "node_type": "lifeline",
        "node_name": ":OrderService",
        "x": 340,
        "y": 80,
        "properties": {"class_name": "OrderService"},
    },
    {
        "node_id": "ll_order",
        "node_type": "lifeline",
        "node_name": ":Order",
        "x": 600,
        "y": 80,
        "properties": {"class_name": "Order"},
    },
]

SEQUENCE_EDGES = [
    {"edge_id": "se1", "source": "ll_customer", "target": "ll_order_service", "rel": "message_sync", "label": "place_order"},
    {"edge_id": "se2", "source": "ll_order_service", "target": "ll_order", "rel": "message_sync", "label": "place"},
    {"edge_id": "se3", "source": "ll_order_service", "target": "ll_order", "rel": "message_async", "label": "ship"},
]


def seed(db: Session) -> None:
    db.query(UmlEdge).filter(
        UmlEdge.diagram_id.in_(["dia_usecase", "dia_class", "dia_sequence"])
    ).delete(synchronize_session=False)
    db.query(UmlNode).filter(
        UmlNode.diagram_id.in_(["dia_usecase", "dia_class", "dia_sequence"])
    ).delete(synchronize_session=False)
    db.query(UmlDiagram).filter(
        UmlDiagram.diagram_id.in_(["dia_usecase", "dia_class", "dia_sequence"])
    ).delete(synchronize_session=False)
    db.flush()

    db.add_all(
        [
            UmlDiagram(
                diagram_id="dia_usecase",
                project_id=PROJECT_ID,
                diagram_name="ECサイト ユースケース",
                diagram_type="usecase",
            ),
            UmlDiagram(
                diagram_id="dia_class",
                project_id=PROJECT_ID,
                diagram_name="ECサイト クラス図 (DDD)",
                diagram_type="class",
            ),
            UmlDiagram(
                diagram_id="dia_sequence",
                project_id=PROJECT_ID,
                diagram_name="注文 シーケンス",
                diagram_type="sequence",
            ),
        ]
    )
    db.flush()

    for n in USECASE_NODES:
        db.add(UmlNode(diagram_id="dia_usecase", properties={}, **n))
    for e in USECASE_EDGES:
        db.add(
            UmlEdge(
                diagram_id="dia_usecase",
                edge_id=e["edge_id"],
                source_node_id=e["source"],
                target_node_id=e["target"],
                relation_type=e["rel"],
            )
        )

    for n in CLASS_NODES:
        db.add(UmlNode(diagram_id="dia_class", **n))
    for e in CLASS_EDGES:
        db.add(
            UmlEdge(
                diagram_id="dia_class",
                edge_id=e["edge_id"],
                source_node_id=e["source"],
                target_node_id=e["target"],
                relation_type=e["rel"],
                label=e.get("label"),
            )
        )

    for n in SEQUENCE_NODES:
        db.add(UmlNode(diagram_id="dia_sequence", **n))
    for e in SEQUENCE_EDGES:
        db.add(
            UmlEdge(
                diagram_id="dia_sequence",
                edge_id=e["edge_id"],
                source_node_id=e["source"],
                target_node_id=e["target"],
                relation_type=e["rel"],
                label=e["label"],
            )
        )

    db.commit()


def main() -> None:
    # Ensure tables exist (alembic upgrade head is the production path; this is a safety net).
    from app.db.session import Base

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed(db)
    print(f"Seeded project '{PROJECT_ID}' with 3 diagrams.")


if __name__ == "__main__":
    main()
