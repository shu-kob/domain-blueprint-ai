from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, ForeignKeyConstraint, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

# JSONB on PostgreSQL, JSON elsewhere (e.g. SQLite for tests).
JsonType = JSON().with_variant(JSONB(), "postgresql")


class UmlDiagram(Base):
    __tablename__ = "uml_diagrams"

    diagram_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), index=True)
    diagram_name: Mapped[str] = mapped_column(String(255))
    diagram_type: Mapped[str] = mapped_column(String(32))  # usecase | class | sequence
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    nodes: Mapped[list["UmlNode"]] = relationship(
        back_populates="diagram", cascade="all, delete-orphan"
    )
    edges: Mapped[list["UmlEdge"]] = relationship(
        back_populates="diagram", cascade="all, delete-orphan"
    )


class UmlNode(Base):
    __tablename__ = "uml_nodes"

    diagram_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
    )
    node_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    node_type: Mapped[str] = mapped_column(String(64))
    node_name: Mapped[str] = mapped_column(String(255))
    properties: Mapped[dict[str, Any]] = mapped_column(JsonType, default=dict)
    x: Mapped[float] = mapped_column(Float, default=0.0)
    y: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(["diagram_id"], ["uml_diagrams.diagram_id"], ondelete="CASCADE"),
    )

    diagram: Mapped[UmlDiagram] = relationship(back_populates="nodes")


class UmlEdge(Base):
    __tablename__ = "uml_edges"

    diagram_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    edge_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_node_id: Mapped[str] = mapped_column(String(64))
    target_node_id: Mapped[str] = mapped_column(String(64))
    relation_type: Mapped[str] = mapped_column(String(64))
    label: Mapped[str | None] = mapped_column(String(255), nullable=True)

    __table_args__ = (
        ForeignKeyConstraint(["diagram_id"], ["uml_diagrams.diagram_id"], ondelete="CASCADE"),
    )

    diagram: Mapped[UmlDiagram] = relationship(back_populates="edges")
