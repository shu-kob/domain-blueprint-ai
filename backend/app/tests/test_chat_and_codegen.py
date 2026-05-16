import io
import zipfile


def test_chat_mock_parses_add_actor(client, seeded):
    res = client.post(
        "/api/uml/chat",
        json={
            "diagram_id": "dia_usecase",
            "model": "claude-sonnet-4.6",
            "messages": [{"role": "user", "content": "アクター 配送業者 を追加"}],
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["operations"], body
    assert body["operations"][0]["op"] == "add_node"
    assert body["operations"][0]["node"]["node_type"] == "actor"
    assert body["operations"][0]["node"]["node_name"] == "配送業者"


def test_chat_requires_messages(client, seeded):
    res = client.post(
        "/api/uml/chat",
        json={"diagram_id": "dia_usecase", "model": "claude-sonnet-4.6", "messages": []},
    )
    assert res.status_code == 400


def test_code_generation_returns_zip(client, seeded):
    res = client.post(f"/api/code/generate?project_id={seeded}")
    assert res.status_code == 200, res.text
    assert res.headers["content-type"] == "application/zip"
    zf = zipfile.ZipFile(io.BytesIO(res.content))
    names = set(zf.namelist())
    assert "README.md" in names
    assert "domain/order.py" in names
    assert "domain/email.py" in names
    assert "domain/money.py" in names
    assert "tests/test_email.py" in names
    assert any(n.startswith("tests/test_sequence_") for n in names)


def test_code_generation_blocked_when_analysis_fails(client, seeded):
    # Inject a cycle by adding an edge that creates one
    client.post(
        "/api/uml/diagrams/dia_class/operations",
        json={
            "operations": [
                {
                    "op": "add_edge",
                    "edge": {
                        "edge_id": "ce_cycle",
                        "source_node_id": "cls_order_line",
                        "target_node_id": "cls_order",
                        "relation_type": "dependency",
                        "label": None,
                    },
                }
            ]
        },
    )
    client.post(
        "/api/uml/diagrams/dia_class/operations",
        json={
            "operations": [
                {
                    "op": "add_edge",
                    "edge": {
                        "edge_id": "ce_cycle2",
                        "source_node_id": "cls_order",
                        "target_node_id": "cls_order_line",
                        "relation_type": "dependency",
                        "label": None,
                    },
                }
            ]
        },
    )
    res = client.post(f"/api/code/generate?project_id={seeded}")
    assert res.status_code == 409
    detail = res.json()["detail"]
    assert any(i["code"] == "CYCLE_DETECTED" for i in detail["issues"])
