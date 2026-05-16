"""Deterministic mock provider for local development.

Parses a few intent patterns from the latest user message and translates them
into UML operations. This is the same shape a real Vertex AI / Claude
integration must return, so downstream code does not need to change.

Supported patterns (Japanese / English mix, case insensitive):
  - "アクター X を追加" / "add actor X"
  - "ユースケース X を追加" / "add usecase X"
  - "クラス X を追加" / "add class X"
  - "X を削除" / "delete X"
  - "X から Y へ <relation>" / "connect X to Y as <relation>"
"""
from __future__ import annotations

import hashlib
import random
import re
from collections.abc import Iterable

from app.ai.base import AIProvider, ChatTurn
from app.schemas.chat import ChatResponse
from app.schemas.uml import EdgePayload, NodePayload, Operation

_ADD_NODE = re.compile(
    r"(?P<jp>アクター|ユースケース|クラス|エンティティ|値オブジェクト|集約)\s*[「\"']?"
    r"(?P<name1>[^「」\"'。\n]+?)[」\"']?\s*(?:を)?\s*追加"
    r"|add\s+(?P<en>actor|usecase|class|entity|value\s*object|aggregate)\s+"
    r"[\"']?(?P<name2>[A-Za-z0-9_ ]+)[\"']?",
    re.IGNORECASE,
)

_DELETE_NODE = re.compile(
    r"(?:「|\"|')?(?P<name>[A-Za-z0-9_ぁ-んァ-ヶー一-龥_]+?)(?:」|\"|')?\s*を\s*(?:削除|消して)"
    r"|delete\s+[\"']?(?P<name_en>[A-Za-z0-9_ ]+)[\"']?",
    re.IGNORECASE,
)

_CONNECT = re.compile(
    r"(?P<src>[A-Za-z0-9_ぁ-んァ-ヶー一-龥]+)\s*(?:から|->|to)\s*"
    r"(?P<dst>[A-Za-z0-9_ぁ-んァ-ヶー一-龥]+)\s*(?:へ|で|として)?\s*"
    r"(?P<rel>association|generalization|dependency|message_sync|message_async)?",
    re.IGNORECASE,
)


_JP_TO_NODE_TYPE = {
    "アクター": "actor",
    "ユースケース": "usecase",
    "クラス": "entity",
    "エンティティ": "entity",
    "値オブジェクト": "value_object",
    "集約": "aggregate_root",
}

_EN_TO_NODE_TYPE = {
    "actor": "actor",
    "usecase": "usecase",
    "class": "entity",
    "entity": "entity",
    "value object": "value_object",
    "valueobject": "value_object",
    "aggregate": "aggregate_root",
}


class MockProvider(AIProvider):
    def chat(self, turn: ChatTurn) -> ChatResponse:
        prompt = _latest_user_text(turn.messages)
        operations = list(_parse_operations(prompt, turn))
        reply = _render_reply(prompt, operations, turn)
        return ChatResponse(reply=reply, operations=operations, model=turn.model)


def _latest_user_text(messages: Iterable) -> str:
    for m in reversed(list(messages)):
        if m.role == "user":
            return m.content
    return ""


def _slug(seed: str, prefix: str) -> str:
    h = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:8]
    return f"{prefix}_{h}"


def _parse_operations(prompt: str, turn: ChatTurn) -> Iterable[Operation]:
    name_to_id = {n.node_name: n.node_id for n in turn.diagram.nodes}

    # --- Add nodes ---
    for match in _ADD_NODE.finditer(prompt):
        if match.group("jp"):
            node_type = _JP_TO_NODE_TYPE[match.group("jp")]
            name = match.group("name1").strip()
        else:
            key = match.group("en").lower().replace(" ", "")
            node_type = _EN_TO_NODE_TYPE.get(key, "entity")
            name = match.group("name2").strip()
        if not name:
            continue
        node_id = _slug(f"{turn.diagram.diagram_id}:{name}", "n")
        name_to_id[name] = node_id
        yield Operation(
            op="add_node",
            node=NodePayload(
                node_id=node_id,
                node_type=node_type,  # type: ignore[arg-type]
                node_name=name,
                properties={"methods": [], "attributes": []},
                x=float(random.randint(80, 720)),
                y=float(random.randint(80, 480)),
            ),
        )

    # --- Delete nodes ---
    for match in _DELETE_NODE.finditer(prompt):
        name = (match.group("name") or match.group("name_en") or "").strip()
        if not name:
            continue
        node_id = name_to_id.get(name)
        if node_id:
            yield Operation(op="delete_node", node_id=node_id)

    # --- Connect nodes ---
    for match in _CONNECT.finditer(prompt):
        src_name = match.group("src").strip()
        dst_name = match.group("dst").strip()
        relation = (match.group("rel") or "association").lower()
        src_id = name_to_id.get(src_name)
        dst_id = name_to_id.get(dst_name)
        if not src_id or not dst_id:
            continue
        edge_id = _slug(f"{turn.diagram.diagram_id}:{src_id}->{dst_id}:{relation}", "e")
        yield Operation(
            op="add_edge",
            edge=EdgePayload(
                edge_id=edge_id,
                source_node_id=src_id,
                target_node_id=dst_id,
                relation_type=relation,  # type: ignore[arg-type]
                label=None,
            ),
        )


def _render_reply(prompt: str, operations: list[Operation], turn: ChatTurn) -> str:
    if not prompt.strip():
        return "プロンプトを入力してください。"
    if not operations:
        return (
            f"[mock:{turn.model}] 図 '{turn.diagram.diagram_name}' "
            f"({len(turn.diagram.nodes)} nodes / {len(turn.diagram.edges)} edges) を確認しました。"
            "操作を読み取れませんでした。'アクター X を追加' や 'X から Y へ association' のように"
            "指示してください。"
        )
    bullets = []
    for op in operations:
        if op.op == "add_node" and op.node:
            bullets.append(f"+ {op.node.node_type} '{op.node.node_name}' を追加")
        elif op.op == "delete_node":
            bullets.append(f"- node '{op.node_id}' を削除")
        elif op.op == "add_edge" and op.edge:
            bullets.append(
                f"~ edge {op.edge.source_node_id} -> {op.edge.target_node_id} "
                f"({op.edge.relation_type})"
            )
        else:
            bullets.append(f". {op.op}")
    return f"[mock:{turn.model}] 以下の操作を提案しました:\n" + "\n".join(bullets)
